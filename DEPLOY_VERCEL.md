# Deploying to Vercel

Since Vercel is a serverless platform, there are some specific requirements compared to traditional hosting:

## 1. Prerequisites

- A Vercel account.
- A GitHub/GitLab repository with this code pushed.
- An external PostgreSQL database (e.g., Neon, Supabase, Railway) because Vercel does not host databases and SQLite will reset on every deployment.
- No background workers (Celery/Redis) are supported directly. Tasks will run synchronously (`CELERY_TASK_ALWAYS_EAGER=True`).

## 2. Configuration Files (Already Created)

- `vercel.json`: Configures the Python runtime and routing.
- `build_files.sh`: Handles static file collection during build.
- `requirements.txt`: Includes `whitenoise` for serving static files.
- `credit_system/wsgi.py`: Updated to expose `app` variable.

## 3. Environment Variables

In your Vercel Project Settings > Environment Variables, add:

| Variable | Value |
|----------|-------|
| `DJANGO_SETTINGS_MODULE` | `credit_system.settings` |
| `SECRET_KEY` | (Your secret key) |
| `DEBUG` | `False` |
| `ALLOWED_HOSTS` | `.vercel.app` (or `*`) |
| `DATABASE_URL` | `postgres://user:password@host:port/dbname` (Your external DB URL) |
| `CELERY_TASK_ALWAYS_EAGER` | `True` (Essential for serverless) |

## 4. Deployment Steps

1. **Push Code to GitHub**:
   ```bash
   git init
   git add .
   git commit -m "Initial commit for Vercel"
   git branch -M main
   # Add your remote origin
   # git remote add origin <your-repo-url>
   # git push -u origin main
   ```

2. **Import Project in Vercel**:
   - Go to [Vercel Dashboard](https://vercel.com/dashboard).
   - Click "Add New..." -> "Project".
   - Import your Git repository.
   - Vercel should auto-detect Django. If not, manual configuration via `vercel.json` will handle it.
   - **IMPORTANT**: In the "Build & Development Settings" section, ensure the Output Directory is empty or default.
   - Add the Environment Variables listed above.

3. **Deploy**:
   - Click "Deploy".
   - Vercel will run the build script (`build_files.sh`).
   - Once deployed, your URL will be live.

## 5. Database Migrations

Since Vercel builds don't easily run migrations against external DBs during build time, you generally run them locally pointing to the remote DB:

```bash
# Locally
export DATABASE_URL="postgres://user:password@host:port/dbname"
python manage.py migrate
```

Or you can add `python manage.py migrate` to `build_files.sh`, but it might fail on timeouts if migrations are heavy.

## 6. Known Limitations on Vercel

- **SQLite**: Do not use `db.sqlite3`. It is ephemeral.
- **Celery**: Background tasks via Redis won't work. We use eager execution (synchronous) instead.
- **File Uploads**: Local file storage (`media/` or `data/`) is ephemeral. Use AWS S3 or similar if you need persistent uploads. (For this project, Excel ingestion happens on startup/request, which might time out if files are large).

### Handling Excel Ingestion on Vercel
The `ingest_data` command normally runs on startup. In serverless, "startup" happens frequently.
- **Recommendation**: Run the ingestion manually via a management command locally against the production DB, or trigger it via a specific API endpoint if needed.
