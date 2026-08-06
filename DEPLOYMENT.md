# Deployment notes

This app runs locally today via `docker compose up -d --build`. This
document is what changes when it moves toward a real production
deployment - most of it is already wired in code and just needs
configuration, not new code.

## 1. Secrets

Copy `.env.example` to `.env` and fill in real values. With
`ENVIRONMENT=production`, the backend refuses to boot if `SECRET_KEY`,
`POSTGRES_PASSWORD`, or `DEFAULT_ADMIN_PASSWORD` are still on their
placeholder values (see `backend/app/core/config.py`,
`Settings.insecure_defaults_in_use()`).

## 2. CORS

Set `CORS_ORIGINS` to your real frontend origin(s), comma-separated
(e.g. `https://matrimony.example.com`). The default `*` is only safe
for local/demo use.

## 3. TLS / reverse proxy

Nothing in this repo terminates TLS - `nginx.conf` serves plain HTTP,
correct for sitting behind a reverse proxy that already handles
certificates. A minimal example with [Caddy](https://caddyserver.com/)
(automatic Let's Encrypt certs):

```
matrimony.example.com {
    reverse_proxy /api/* backend:8000
    reverse_proxy /uploads/* backend:8000
    reverse_proxy frontend:80
}
```

Any reverse proxy works the same way (Traefik, nginx-with-certbot,
a managed load balancer) - the requirement is just that it terminates
TLS and forwards to the `frontend` (port 80) and `backend` (port 8000)
containers.

## 4. Outbound email (OTP, password reset, notifications)

`EMAIL_PROVIDER=console` (default) just logs emails - see them with
`docker compose logs backend`. Set `EMAIL_PROVIDER=smtp` and the
`SMTP_*` variables to actually send once you have real credentials
(any standard SMTP provider works - SES, SendGrid, Postmark, etc. all
expose an SMTP endpoint).

## 5. Photo storage

`STORAGE_BACKEND=local` (default) writes to the `matrimony_uploads`
Docker volume - fine for a single server. Set `STORAGE_BACKEND=s3`
plus the `S3_*` variables to write to an S3-compatible bucket instead
(AWS S3, Cloudflare R2, MinIO, ...) - no code changes needed, see
`backend/app/services/storage_service.py`.

## 6. Error tracking

Set `SENTRY_DSN` to enable Sentry (the `sentry-sdk` dependency is
already installed and wired in `backend/app/main.py`; it's a no-op
until a DSN is set).

## 7. Database backups

`scripts/backup_db.sh` (Linux/Mac) or `scripts/backup_db.ps1`
(Windows) dumps the Postgres database from the running container.
Schedule it via cron or Task Scheduler; it keeps the last 14 backups.
There's no automatic restore path - restoring is
`docker exec -i <container> psql -U matrimony_user telugu_matrimony < backup.sql`.

## 8. CI

`.github/workflows/ci.yml` runs the backend pytest suite (against real
Postgres + Elasticsearch service containers) and builds the frontend
on every push once this repo has a GitHub remote.

## 9. What's intentionally out of scope for now

- Payment processing: `User.is_premium` exists as a data flag, toggled
  today via the admin panel. Wiring a real gateway (Razorpay/Stripe)
  is a separate piece of work once a merchant account exists.
- Multi-worker rate limiting: `slowapi`'s in-memory storage only
  enforces limits per-process. Running more than one backend replica
  needs `Limiter(storage_uri="redis://...")` instead.
- SMS/phone OTP: only email OTP is implemented. Adding SMS needs a
  provider account (Twilio/MSG91) - the same `OTPCode` model and
  `otp_service` already support it, just needs an `SMSProvider`
  alongside `email_service.EmailProvider`.
