## Run
docker compose up --build

## Swagger
http://localhost:8000/api/docs/

## Demo Flow
1. OTP request → 202
2. Rate limit → 429
3. Wrong OTP → failure
4. Lockout → 423
5. Correct OTP → JWT issued
6. Audit logs → JWT protected
7. Celery logs visible in worker