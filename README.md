# Event Manager

JWT-secured Event Manager API built with Django REST Framework plus a lightweight React client to exercise the endpoints. Users can register/login, rotate tokens, create and manage events with capacity, filter lists, and register/unregister for future events.

## Project structure

```
event_manager/
├─ config/              # Django settings/urls/wsgi
├─ events/              # App code (models, services, serializers, views, tests)
frontend/               # React demo client (Vite)
manage.py
requirements.txt
```

## Quickstart

### Backend (Django API)

**Prerequisites:** Python 3.10+, pip

**First time setup:**
```powershell
# Create virtual environment
python -m venv .venv

# Activate virtual environment (Windows)
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate
```

**Start the backend server:**
```powershell
# Activate virtual environment
.venv\Scripts\activate

# Start Django server
python manage.py runserver
```

Or use the helper script: `.\start-backend.ps1`

The API will be available at `http://localhost:8000`

Environment knobs (optional):

- `DJANGO_SECRET_KEY` – secret key (defaults to dev value)
- `DEBUG` – `true`/`false` (default `true`)
- `ALLOWED_HOSTS` – comma list (default `*`)

API docs:

- Swagger UI: `http://localhost:8000/api/docs/`
- ReDoc: `http://localhost:8000/api/redoc/`
- Raw schema: `http://localhost:8000/api/schema/`

### Auth endpoints

- `POST /api/auth/register/` → `{user, tokens}` - Register new user, returns access and refresh tokens
- `POST /api/auth/login/` → `{user, tokens}` - Login user, returns access and refresh tokens
- `POST /api/auth/token/refresh/` → `{access, refresh}` - Refresh access token and rotate refresh token
- `POST /api/auth/token/verify/` → `{valid, exp}` - Verify if access token is valid

**Token Rotation System:**
- **Access Token Lifetime**: 1 hour
- **Refresh Token Lifetime**: 1 day
- **Token Rotation**: Enabled - refresh tokens are rotated on each refresh
- **Token Blacklisting**: Enabled - old refresh tokens are blacklisted after rotation
- **Automatic Refresh**: Frontend automatically refreshes expired access tokens using the refresh token
- When an access token expires (401 error), the frontend automatically:
  1. Uses the refresh token to get a new access token
  2. Receives a new rotated refresh token
  3. Retries the original request with the new access token

### Event endpoints

Base path `/api/events/` (JWT required):

- `GET /api/events/` – list, supports `status=future|past`, `event_type`, `start_after`, `end_before`
- `GET /api/events/mine/` – events created by caller
- `POST /api/events/` – create (`name`, `description`, `start_date`, `end_date`, `event_type`, `capacity`)
- `PATCH /api/events/{id}/` – edit (creator only)
- `POST /api/events/{id}/register/` – register (future events, respects capacity)
- `POST /api/events/{id}/unregister/` – unregister (future events)

## Tests

```bash
pytest
```

Includes auth/token flow, event CRUD, capacity rules, permissions, and filtering/past-event registration.

### Frontend (React)

**Prerequisites:** Node.js 18+, npm

**Installing Node.js (if not already installed):**

1. **Download Node.js:**
   - Visit https://nodejs.org/
   - Download the LTS version (recommended)
   - Run the installer and follow the setup wizard
   - Make sure to check "Add to PATH" during installation

2. **Verify installation:**
   ```powershell
   node --version
   npm --version
   ```

3. **If Node.js is installed but not recognized:**
   - Restart your terminal/PowerShell window
   - Or restart your computer to refresh environment variables

**First time setup:**
```powershell
cd frontend
npm install
```

**Start the frontend server:**
```powershell
cd frontend
npm run dev
```

Or use the helper script: `.\start-frontend.ps1`

The frontend will be available at `http://localhost:5173`

**Note:** Configure API base URL (optional) by creating `frontend/.env`:
```
VITE_API_BASE=http://localhost:8000/api
```

Features:

- Register/login against the API
- Create events with type, capacity, start/end
- Filter by status (future/past) and type
- Register/unregister with capacity awareness

## Notes

- Custom user model `events.UserProfile` extends `AbstractUser` with an `organization` field.
- SQLite is default; swap `DATABASES` in `config/settings.py` if needed.
- CORS is open for local dev; tighten for production.

