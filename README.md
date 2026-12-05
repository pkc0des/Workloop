# Workloop

A workspace for freelancers: keep every project and every client conversation in one place.

> **Status:** early prototype, used to validate the idea. Features may change or be cut.

## Features

- **Accounts:** sign up, log in, log out. Users have a role (freelancer by default; clients will join by invite later).
- **Dashboard:** active projects, number of clients, and revenue for the year so far.
- **Projects:** create a project (name, client, status, charge, due date, colour), list your projects, and open a project page.
- **Messages:** each project has a message thread. New messages are sent without reloading the page.

Coming later: clients, an inbox for all messages, invoices, settings.

## Tech stack

- Python and Django 6.1
- SQLite
- Plain HTML templates, modular CSS, and vanilla JavaScript (no frameworks or build step)

## Getting started

```bash
git clone <repo-url> workloop
cd workloop

python3 -m venv .venv
source .venv/bin/activate
pip install "django>=6.1,<6.2"

python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/, register an account, and you'll land on the dashboard.

To use the Django admin, create a superuser with `python manage.py createsuperuser` and go to `/admin/`.

## Project layout

```
workloop/      Project settings and root URLs
core/          Shared layout.html, base and motion CSS, public landing page
accounts/      Custom User model, register/login/logout
dashboard/     Project and Message models, dashboard, project pages, messaging JS
```

Each app keeps its own templates at `<app>/templates/<app>/` and its own static files at `<app>/static/<app>/`.

## URLs

| Path | What it is |
| --- | --- |
| `/` | Landing page |
| `/accounts/register/`, `/accounts/login/`, `/accounts/logout/` | Auth (logout is POST only) |
| `/dashboard/` | Dashboard |
| `/dashboard/create/` | New project |
| `/dashboard/view_projects/` | All your projects |
| `/dashboard/projects/<id>/` | One project and its messages |
| `/dashboard/projects/send_message` | JSON endpoint for sending a message (POST) |

## Notes

- `TIME_ZONE` is set to `America/Denver`. Dates are stored in UTC and shown in that time zone.
