# Running this app

## About this application

This is an intentionally vulnerable Django web app/API, built as a hands-on lab for an API security training course. It's used to practice identifying and exploiting common API vulnerabilities (broken auth, injection, insecure REST/GraphQL endpoints, etc.) in a safe, isolated environment. **Never run this on a production network or expose it to the internet.**

### Vulnerabilities included

- **SQL injection** — raw/string-formatted queries (`user_token_lookup`, `user_detail`, `yamlconfig_detail`, `server_detail`, and the `ServerViewSet`/`YAMLConfigViewSet`/`ConfigurationItemViewSet` raw querysets)
- **NoSQL injection** — MongoDB `$where` clause built from unsanitized input (`check_tasks`)
- **Broken Object Level Authorization (BOLA)** — `user_detail` allows GET/PUT/PATCH/DELETE on any user by ID with no auth check, exposing password hashes
- **Mass assignment** — `RegisterForm` allows overwriting protected user fields
- **Insecure deserialization (RCE)** — `pickle` (`verify_token`, `verify_token_api`), `jsonpickle` (`verify_token_json`), unsafe `yaml.load()` (`yaml_config_parser`)
- **Server-Side Template Injection (SSTI)** — Jinja2 template built from user input (`mathcalculator`)
- **Server-Side Request Forgery (SSRF)** — the app fetches any URL a user supplies (`network_troubleshooter`)
- **Path traversal / arbitrary file read** — unsanitized filename params (`secure_file_downloader`, `download_admin_file`)
- **JWT signature not verified** — `jwt.decode(token, verify=False)` (`user_token_lookup`)
- **Insecure Django configuration** — `DEBUG=True`, `ALLOWED_HOSTS=['*']`, unsalted MD5 password hashing, no password validators, `FILE_UPLOAD_PERMISSIONS=0o777`, insecure cookie/XSS header settings, CORS wide open (`CORS_ORIGIN_ALLOW_ALL=True`)

Everything needed is in this folder: the app source, the `Dockerfile`,
and `docker-compose.yml`.

## Quick start

1. Install Docker Desktop (or Docker Engine + Compose).
2. Clone this repo, then from inside it run:
   ```
   docker compose up -d --build
   ```
3. Open http://localhost:8000

To stop: `docker compose down` (add `-v` to also wipe the database volume).
