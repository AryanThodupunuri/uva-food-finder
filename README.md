[![Review Assignment Due Date](https://classroom.github.com/assets/deadline-readme-button-22041afd0340ce965d47ae6ef1cefeee28c7c493a6346c4f15d667ab976d596c.svg)](https://classroom.github.com/a/k4pNZww7)

# Food Waste Finder

A simple Django application that helps student clubs and organizations share leftover food with campus groups. This repository implements the backend (Django + django-allauth) and server-rendered templates for user dashboards, membership requests, and a posts scaffold. We will be updating this repository as new features are added.

## Key features

- Google OAuth login (django-allauth)
- Persistent user roles (`student` / `club`) via `UserProfile`
- Role-based dashboards and routing
- DB-backed membership-request workflow (users submit requests, admins approve/deny)
- API endpoint to expose authenticated user info for frontends

## Tech stack

- Python 3.11+ (use the version in `requirements.txt`)
- Django 5.x
- django-allauth for social login
- WhiteNoise for static file serving (development)

## Quick start (development)

1. Clone the repo and cd into the project root:

```bash
git clone <repo-url>
cd project-a-07
cd food_waste_finder
```

2. Create and activate a virtual environment (zsh/macOS):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip setuptools wheel
pip install -r ../requirements.txt
```

3. Environment variables

Create a `.env` in the project root (the project uses python-dotenv). Minimal keys:

```
DJANGO_SECRET_KEY=change-me-to-a-long-random-string
# Option A: use DB-backed SocialApp in admin (recommended)
# Option B (fallback): set CLIENT_ID / CLIENT_SECRET (or GOOGLE_CLIENT_ID / GOOGLE_CLIENT_SECRET)
CLIENT_ID=your-google-client-id
CLIENT_SECRET=your-google-client-secret
ENVIRONMENT=development
```

4. Database & runserver

```bash
# from food_waste_finder/
python manage.py migrate
python manage.py createsuperuser   # optional, for admin
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser.

## Google OAuth setup (recommended: create a SocialApp in Django admin)

1. In Google Cloud Console create an OAuth 2.0 Client ID (Web application).
   - Add this Authorized redirect URI for local dev:
     `http://localhost:8000/accounts/google/login/callback/`
2. Start the dev server and sign in to Django admin (http://localhost:8000/admin/) as a superuser.
3. In Admin → Sites, verify the `Site` domain matches your host (e.g., `localhost:8000` or `127.0.0.1:8000`).
4. In Admin → Social applications, create a new SocialApp:
   - Provider: `google`
   - Name: e.g. `Google OAuth`
   - Client id / Secret: values from Google Cloud
   - Sites: attach the `localhost:8000` site

Notes: allauth prefers the `SocialApp` DB entry; `settings.py` also allows client id/secret fallbacks via env vars.

## Where key code lives

- `apps/accounts/models.py` — `UserProfile` and `ClubMembershipRequest` models; `.approve()` sets `profile.role = 'club'`.
- `apps/accounts/views.py` — membership request views and role-based dashboards.
- `apps/accounts/views_api.py` — `me` endpoint: returns `{email, name, role}` for the authenticated user.
- `apps/accounts/oauth_utils.py` — small helpers and signal handlers for socialaccount events.
- `apps/accounts/admin.py` — admin actions to approve/deny membership requests.

## Membership flow (how to become a club member)

1. User (signed-in) visits `/accounts/membership/request/` and submits a request (message + optional proof file).
2. A `ClubMembershipRequest` row is created with status `pending`.
3. An administrator inspects the request in Django Admin and approves it using the admin action — `.approve()` updates the user's `UserProfile.role` to `club`.
4. After approval the user's role is visible at `/accounts/api/me/` and they are routed to the club dashboard.

## Testing

- Run unit tests:

```bash
# from food_waste_finder/
python manage.py test
```

- The repository includes unit tests for accounts (UserProfile and membership flows). If tests fail with `ModuleNotFoundError: No module named 'django'`, make sure your virtualenv is activated and `pip install -r requirements.txt` completed successfully.

## Next-sprint priorities (recommended)

- Direct messaging between users (DMs)
- Switch proof uploads to S3 (use `django-storages[boto3]` in production)
- Add email notifications for membership requests & approvals
- Add unit/integration tests and CI (GitHub Actions)

## Developer notes & tips

- Secrets: never commit `.env` or `db.sqlite3` to the repo. Add local DB to `.gitignore`.
- SocialApp host exactness: the redirect URI host/port must exactly match the Google Cloud redirect and the `Site` domain in Django Admin. Use the same host (localhost vs 127.0.0.1) across all configs.
- To create a SocialApp programmatically (for automation):

```bash
python manage.py shell
```
```python
from allauth.socialaccount.models import SocialApp
from django.contrib.sites.models import Site
site = Site.objects.get(pk=1)
app = SocialApp.objects.create(provider='google', name='Google', client_id='YOUR_CLIENT_ID', secret='YOUR_CLIENT_SECRET')
app.sites.add(site)
app.save()
```

## Contributing

- If you open a PR, please add a short description of how to test your change and reference any related issues. CI will run tests on PRs once configured.

## Contact / support

- If you run into OAuth issues, check the browser URL for `error=` (e.g. `redirect_uri_mismatch`) and verify the Google Cloud redirect URIs and the Site domain in Django admin.

