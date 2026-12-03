package com.quickbite.notification;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;
import java.util.Map;

@RestController
public class DatabaseController {
    private final JdbcTemplate jdbc;
    public DatabaseController(JdbcTemplate jdbc) { this.jdbc = jdbc; }

    @GetMapping("/health/database")
    public Map<String, Object> database() {
        return Map.of("service", "notification-service", "database", jdbc.queryForObject("SELECT current_database()", String.class),
                "result", jdbc.queryForObject("SELECT 1", Integer.class));
    }
}
