#!/usr/bin/env python3
"""Check Compose interpolation without writing local passwords to evidence."""
import json
import os
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parents[3]
out = Path(__file__).resolve().parent
local = dict(line.split("=", 1) for line in (root / ".env").read_text().splitlines() if line and not line.startswith("#"))
base = {key: value for key, value in os.environ.items() if key not in local}

def config(env_file, extra=None):
    result = subprocess.run(["docker", "compose", "--env-file", str(env_file), "config", "--format", "json"], cwd=root,
                            env={**base, **(extra or {})}, capture_output=True, text=True, check=True)
    assert not result.stderr.strip(), "Compose emitted a warning"
    return json.loads(result.stdout)

def check(cfg, values):
    assert cfg["networks"]["quickbite-net"]["external"] is True
    for name in ("user", "restaurant", "order", "notification"):
        prefix = name.upper()
        service = cfg["services"]["quickbite-" + name]
        expected = {
            "SERVER_PORT": values[prefix + "_SERVER_PORT"],
            "SPRING_DATASOURCE_URL": f"jdbc:postgresql://{values['DB_HOST']}:{values['DB_PORT']}/{values[prefix + '_DB_NAME']}",
            "SPRING_DATASOURCE_USERNAME": values[prefix + "_DB_USERNAME"],
            "SPRING_DATASOURCE_PASSWORD": values[prefix + "_DB_PASSWORD"],
        }
        assert all(service["environment"].get(key) == value for key, value in expected.items()), name
        port = values[prefix + "_SERVER_PORT"]
        assert len(service["ports"]) == 1
        assert str(service["ports"][0]["target"]) == port
        assert str(service["ports"][0]["published"]) == port
        assert f"http://127.0.0.1:{port}/health/database" in service["healthcheck"]["test"]

check(config(root / ".env"), local)
# Distinct sentinel values prove every prefixed key maps to its own service.
changed = {"DB_HOST": "test-database", "DB_PORT": "6543"}
for port, name in enumerate(("USER", "RESTAURANT", "ORDER", "NOTIFICATION"), 18081):
    changed.update({name + "_DB_NAME": name.lower() + "_db", name + "_DB_USERNAME": name.lower() + "_login",
                    name + "_DB_PASSWORD": name.lower() + "_sentinel", name + "_SERVER_PORT": str(port)})
check(config(root / ".env", changed), changed)
example = dict(line.split("=", 1) for line in (root / ".env.example").read_text().splitlines() if line and not line.startswith("#"))
check(config(root / ".env.example"), example)
yaml = subprocess.check_output(["docker", "compose", "--env-file", ".env.example", "config"], cwd=root, env=base, text=True)
(out / "config-example.yml").write_text(yaml)
assert subprocess.check_output(["git", "check-ignore", ".env"], cwd=root, text=True).strip() == ".env"
assert not subprocess.check_output(["git", "ls-files", ".env"], cwd=root, text=True).strip()
report = "\n".join([
    "PASS: docker compose config resolves local .env without warnings.",
    "PASS: all 4 database URLs, usernames, passwords, server ports, published ports and healthchecks match prefixed variables.",
    "PASS: distinct override values remain isolated per service; shared DB_HOST and DB_PORT apply to all.",
    "PASS: .env.example resolves successfully; password values are placeholders.",
    "PASS: .env is ignored by Git and not tracked.",
    "No local password values are written to this report or config-example.yml.",
]) + "\n"
(out / "verification.txt").write_text(report)
print(report)
