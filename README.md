# Homeward

Homeward is a **Lost Pet Alert & Street Sighting Tracker** built for CSIT327-G1 (Information Management 2). Django handles the backend and renders the frontend through Django templates with Bootstrap 5 and custom CSS/JS. The deployed system uses **Supabase PostgreSQL** for accounts, sessions, neighborhood zones, lost-pet cases (including photos), and status history, and runs publicly over HTTPS on **Render**. Python `3.15.2` is pinned in [`.python-version`](.python-version), and Django `6.1.3` and all other dependencies are pinned in [`requirements.txt`](requirements.txt).

- **Deployment Link:** https://homeward-pbjg.onrender.com/ *(first load after inactivity may take up to a minute to wake up on Render's free tier)*
- **Health Check Endpoint:** https://homeward-pbjg.onrender.com/health/
- **Public GitHub Repository:** https://github.com/dellisyoss/Homeward-Tolentino-PreciousAnn-G01
- **Documentation:** [Final SDD (PDF)](docs/Homeward-Tolentino-PreciousAnn-G01-SDD.pdf) · [PD2 Completion Report](docs/Homeward-Tolentino-PreciousAnn-G01-PD2.pdf) · [PD3 Hardening Report](docs/Homeward-Tolentino-PreciousAnn-G01-PD3.pdf)

---

## Test Accounts (Test Passwords Only)

Use these dedicated test accounts on the deployed site at https://homeward-pbjg.onrender.com/accounts/login/:

| Role | Email | Test Password | Full Name |
| --- | --- | --- | --- |
| **Member** | `test@gmail.com` | `account1234` | Tester Test |
| **Administrator** | `admin@gmail.com` | `admin1234` | Admin |

> **Sample Data:** The live Supabase PostgreSQL database is pre-populated with **365 Metro Cebu neighborhood zones** (13 LGUs and their barangays) and **3 active (`Lost`) lost-pet cases** (including a pet photo) so both Member and Administrator workflows can be tested immediately.

---

## Implemented Features

### Standard Features — User Accounts & Roles (F-01)
- **Registration:** Creates a `Member` account with a case-insensitive unique email, required full name, and optional contact number. Passwords are validated and hashed using Django's password hashers.
- **Login, Logout & Password Reset:** Members and Administrators sign in by email and land on role-specific dashboards. Protected routes require authentication, cross-role dashboard access returns HTTP `403`, and logout invalidates the session. Password reset prints to the console locally and uses Resend HTTPS API on Render when `RESEND_API_KEY` and `PASSWORD_RESET_FROM_EMAIL` are configured.
- **Profile & Custom Admin User Management (F-08):** Users view and edit their own details in **My profile**. Administrators use Homeward's custom **Manage users** interface (Django's default `/admin/` is disabled) to search, create, edit, deactivate, and reactivate accounts.

### Core Feature — Lost-Pet Case Management (F-02), Status Tracking (F-05), & Admin Zones (F-08)
- **Lost-Pet Case Management (F-02):** Members create, view, edit, and delete their own lost-pet cases (`pet_name`, `species`, optional `breed`, `color`, optional `description`, `lost_at` in Philippine time UTC+8, `last_known_location`, neighborhood `zone`, and optional photo). Photos accept JPEG, PNG, or WebP up to 2 MB / 12 MP, are normalized to JPEG, stored as binary (`BYTEA`) in PostgreSQL (`cases.photo_data`), and served through an authorized endpoint.
- **Active Case Browsing & Metro Cebu Zones:** Signed-in members can browse and individually view active (`Lost` / `Stale`) cases in read-only mode; non-active cases of other members and all edit/delete actions remain restricted to the case owner or an Administrator. All 13 Metro Cebu LGUs and their barangays (365 zones) are pre-seeded via `cases/migrations/0003_seed_metro_cebu_zones.py` and paired with a searchable zone picker (`static/js/zone-picker.js`).
- **Case Status Tracking (F-05):** Enforces allowed status transitions (`LOST`, `FOUND`, `STALE`, `CLOSED`; `CLOSED` cannot reopen) and records every status change (including initial `LOST`) in `case_status_history`.
- **Admin Zone & Case Management (F-08):** Administrators add and rename unique neighborhood zones and manage all lost-pet cases through Homeward's custom Administrator dashboard.

### PD3 Hardening & Production Resilience
- Server-side validation on all forms, CSRF protection on all POST actions, duplicate-submission prevention (`submission_key` UUID unique constraint + atomic transactions), query optimization (`select_related`), PostgreSQL Row Level Security on Supabase tables, and custom `404.html` and `500.html` error pages.
- **94 automated Django tests** (`accounts`, `cases`, `homeward`) covering accounts, access control, lost-pet case CRUD, Metro Cebu zones, duplicate prevention, and custom error responses.

---

## Deployment Steps Followed (Render + Supabase)

1. **Provision Supabase PostgreSQL Database**
   - Created a hosted PostgreSQL database on **Supabase** (SQLite is not used in production).
   - Opened **Connect → Session pooler** (port `5432`) and copied the exact `DB_HOST`, `DB_USER`, `DB_NAME=postgres`, `DB_PORT=5432`, `DB_SSLMODE=require`, and database password.
2. **Configure Production Settings (`homeward/production.py`)**
   - Enforced `DEBUG = False`, disabled local SQLite fallback, required PostgreSQL credentials from environment variables, automatically registered `RENDER_EXTERNAL_HOSTNAME` in `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS`, enabled HTTPS proxy headers (`SECURE_PROXY_SSL_HEADER`), `SECURE_SSL_REDIRECT`, HSTS, and secure `HttpOnly` / `SameSite=Lax` cookies, and configured **WhiteNoise** (`CompressedManifestStaticFilesStorage`) for static files.
3. **Define Render Web Service (`render.yaml` & `build.sh`)**
   - Connected the public GitHub repository's `main` branch (auto-deploy on commit) to a Render Python Web Service using [`render.yaml`](render.yaml) (Singapore region).
   - Set the build command to `bash build.sh` ([`build.sh`](build.sh)): installs pinned dependencies from [`requirements.txt`](requirements.txt), runs `python manage.py check --deploy --fail-level WARNING`, runs `python manage.py collectstatic --noinput`, applies all migrations via `python manage.py migrate --noinput`, and runs idempotent `python manage.py bootstrap_admin`.
   - Set the start command to **Gunicorn**:
     ```bash
     python -m gunicorn homeward.wsgi:application --bind 0.0.0.0:$PORT --workers 2 --access-logfile - --error-logfile -
     ```
   - Configured the Render health check path to `/health/`.
4. **Configure Render Environment Variables**
   - Added production secrets exclusively in the Render dashboard (never committed to Git): `DJANGO_SETTINGS_MODULE=homeward.production`, `DJANGO_DEBUG=False`, `DJANGO_SECRET_KEY`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`, `DB_SSLMODE`, and optional `BOOTSTRAP_ADMIN_*` / `RESEND_API_KEY` / `PASSWORD_RESET_FROM_EMAIL`.
5. **Verify Deployed Application**
   - Verified `/health/` returns HTTP `200` with `{"status": "ok"}`.
   - Verified static assets (CSS, JS, logo) load over HTTPS via WhiteNoise.
   - Verified invalid URLs render Homeward's custom `404` page (never a Django debug page).
   - Verified Member and Administrator logins, Lost-Pet Case CRUD, zone picker, and role restrictions in a private/incognito browser window.

---

## Set Up or Run Locally (Windows PowerShell)

Run these commands from the repository root (the folder containing `manage.py`).

### 1. Clone or update the repository

```powershell
git clone https://github.com/dellisyoss/Homeward-Tolentino-PreciousAnn-G01.git homeward
Set-Location homeward
git switch develop
git pull --ff-only origin develop
```

### 2. Create the virtual environment and install dependencies

```powershell
if (-not (Test-Path .venv/Scripts/python.exe)) { py -3.15 -m venv .venv }
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

If `py` opens the Microsoft Store, invoke the installed Python 3.15 interpreter directly:

```powershell
& "$env:LOCALAPPDATA\Python\pythoncore-3.15-64\python.exe" -m venv .venv
```

### 3. Configure `.env`

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

- Set `DJANGO_DEBUG=True`, `DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1`, and a generated `DJANGO_SECRET_KEY` (wrapped in single quotes):
  ```powershell
  .\.venv\Scripts\python.exe -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
  ```
- To connect locally to Supabase PostgreSQL, copy the **Session pooler** credentials (`DB_HOST`, `DB_USER`, `DB_PASSWORD`, `DB_NAME=postgres`, `DB_PORT=5432`, `DB_SSLMODE=require`) into `.env`.
- Locally (`homeward.settings`), if PostgreSQL values are left as `CHANGE_ME` or unreachable, Django automatically falls back to local SQLite (`db.sqlite3`). This fallback is strictly disabled in `homeward.production`.
- Never commit `.env`, database credentials, `db.sqlite3`, or `.venv/`.

### 4. Check, migrate, and run

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8001
```

Open http://127.0.0.1:8001/accounts/login/, http://127.0.0.1:8001/accounts/signup/, or http://127.0.0.1:8001/health/.

---

## Run Automated Tests & Production Check

```powershell
.\.venv\Scripts\python.exe manage.py test
.\.venv\Scripts\python.exe scripts\check_production.py
```

`manage.py test` runs all 94 tests across `accounts`, `cases`, and `homeward`. `scripts/check_production.py` verifies `homeward.production` settings (`check --deploy`, `collectstatic`, HTTPS redirect, HSTS, CSRF, secure cookies, custom 404, and `/health/`) without writing application data.

---

## GitHub Branching Strategy

- `main` is the production deployment branch (auto-deployed by Render).
- `develop` is the integration branch.
- Work branches (`feature/*`, `fix/*`, `hardening/*`, `test/*`, `deploy/*`) are created from `develop`, merged via Pull Request into `develop`, and released via Pull Request from `develop` into `main`. Merged branches are preserved for commit history verification.
