# Session 05 — Exercise 03: Cấu hình biến môi trường qua .env

Bốn ứng dụng Spring Boot dùng chung DB_HOST, DB_PORT và có nhóm cấu hình riêng USER_*, RESTAURANT_*, ORDER_*, NOTIFICATION_*. docker-compose.yml nội suy tên database, username, password và port bằng ${...}. SERVER_PORT, ánh xạ cổng và healthcheck cùng lấy port theo dịch vụ.

## Chuẩn bị

Yêu cầu JDK 17, Docker Desktop; database quickbite-db đang chạy và tham gia mạng external quickbite-net (bài 2).

```bash
cp .env.example .env
```

Sửa các biến *_DB_PASSWORD trong .env cho khớp database local. Giá trị CHANGE_ME trong .env.example chỉ là chỗ trống, không phải mật khẩu hoạt động. Mẫu dùng database postgres cho cả 4 dịch vụ; có thể đặt tên database và tài khoản riêng qua các nhóm biến.

## Kiểm tra nội suy

```bash
docker compose config
python3 homework/session_05/exercise_03/verify.py
```

.env được Compose tự đọc từ thư mục dự án để nội suy; environment ánh xạ các biến có prefix sang SPRING_DATASOURCE_* mà Spring Boot nhận. Không cần env_file để đưa toàn bộ biến của cả 4 dịch vụ vào từng container.

## Build và chạy

```bash
bash build.sh
docker compose up -d --wait
docker compose ps
```

Dừng backend bài 2 trước nếu cổng 8081–8084 đang được sử dụng, hoặc sửa *_SERVER_PORT trong .env. Tag image và Dockerfile kế thừa bài 2, sử dụng linux/amd64 trên Apple Silicon.

## Bằng chứng nộp bài

.env nằm trong .gitignore; chỉ .env.example với mật khẩu đã thay bằng CHANGE_ME được đưa lên Git. config-example.yml là đầu ra thực tế của `docker compose --env-file .env.example config`; verification.txt ghi kết quả kiểm tra với .env local mà không lưu mật khẩu.

Ảnh chụp Terminal thực tế do người dùng cung cấp: [env_config.png](homework/session_05/exercise_03/env_config.png). Ảnh hiển thị phần cuối cấu hình nội suy, mật khẩu mẫu CHANGE_ME và mạng external quickbite-net. Để ảnh chỉ hiển thị cấu hình mẫu đã ẩn mật khẩu, chạy:

```bash
docker compose --env-file .env.example config
```
