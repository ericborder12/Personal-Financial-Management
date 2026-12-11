# Copilot instructions

## Project architecture

- This is a personal finance app with a React 19/Vite/Tailwind frontend in `frontend/` and a Django 5.2 + Django REST Framework API in `backend/`. Postgres is used for development and Neon Postgres in production.
- The frontend is served at `/`; it calls the API through same-origin `/api`. During local development Vite proxies `/api` to Django at `localhost:8000` (`frontend/vite.config.js`). Vercel routes `/api`, `/admin`, and `/static` to the backend and all other paths to the frontend (`vercel.json`).
- Backend URL composition starts in `backend/config/urls.py`, which includes account/auth and finance routes. `backend/accounts/` owns the custom email-based user and session authentication; `backend/finance/` owns finance models, serializers, API views, signals, and AI Q&A.
- Frontend bootstrap wraps `Root` with `AuthProvider` (`frontend/src/main.jsx`). `Root` gates the app on session auth; `App.jsx` switches between authenticated finance pages. Keep HTTP/CSRF behavior in `frontend/src/api/`, reusable data-fetching/state in `frontend/src/hooks/`, and page-specific UI in `frontend/src/pages/` and `frontend/src/components/`.
- New users receive a profile, default categories, and an initial cash account through `backend/finance/signals.py`. Finance data is user-owned; keep tenant scoping consistent across querysets and serializer validation.

## Build, test, and lint

Run commands from the indicated directory:

```bash
# Start Postgres, migrate, and launch Django + Vite together (requires backend/.venv)
./dev.sh

# Backend test suite, using a temporary SQLite database (no Docker required)
cd backend
DATABASE_URL=sqlite:////tmp/finance-test.sqlite3 .venv/bin/pytest -q

# One backend test (replace module/function with the test being changed)
DATABASE_URL=sqlite:////tmp/finance-test.sqlite3 .venv/bin/pytest -q finance/tests/test_transactions_api.py::test_create_transfer_via_api

# Check whether model changes need migrations
DATABASE_URL=sqlite:////tmp/finance-test.sqlite3 .venv/bin/python manage.py makemigrations --check --dry-run

# Frontend lint and production build
cd frontend
npm run lint
npm run build

# Build the frontend and copy its output to the root dist/ directory
cd ..
npm run build
```

For backend tests, `backend/pytest.ini` selects `config.settings`; `backend/conftest.py` provides shared API clients/users and an in-memory email backend. Tests are grouped under each Django app's `tests/` directory.

## Codebase conventions

- Django REST Framework defaults to authenticated sessions (`backend/config/settings.py`). Preserve cookie + CSRF semantics; frontend requests use `credentials: "include"` and obtain/send the CSRF token in `frontend/src/api/client.js`.
- Scope every finance queryset to `request.user`, assign ownership from the authenticated request when creating records, and validate related accounts/categories belong to that same user. The API's default permission is authenticated; explicitly opt public endpoints into `AllowAny` where needed.
- Put request/response validation and serialization in DRF serializers; enforce core financial invariants in models too. Monetary values are integer amounts (not floating point); `StrictIntegerField` rejects floats and booleans. Keep transaction/account transfer rules aligned between serializer validation and model validation.
- Use Django migrations for schema changes. The README notes production migrations are run manually against the deployed database; Vercel does not run them automatically.
- Frontend API calls should go through the existing API modules rather than ad hoc `fetch`, so errors, session credentials, and CSRF retry behavior remain consistent. Hooks wrap API access and expose loading/error/refresh state to pages.
- User-facing UI and backend validation messages are primarily in Vietnamese; follow that language in the corresponding surface.
