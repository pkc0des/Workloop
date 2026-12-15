# Workloop

A workspace for freelancers: keep every project and every client conversation in one place.

> **Status:** early prototype, built to validate the idea. Features may change or be cut. It isn't production-ready (see [Running it in production](#running-it-in-production)).

## Features

- **Two kinds of accounts.** Sign up as a freelancer or as a client. Freelancers create projects; clients see the projects they've been added to.
- **Dashboard.** Active projects, number of clients (or freelancers, for a client), unread messages, and revenue for the year so far.
- **Projects.** Create a project (name, client, status, charge, due date, colour), list your projects, and open a project page.
- **Connect a client.** On the project page, a freelancer adds a client by the email on their client account.
- **Messages.** Each project has a message thread between the freelancer and the client. Messages send without a page reload and can carry one image.
- **Unread tracking.** Messages from the other person count as unread until you open the project. The sidebar shows the total.
- **Review flow.** The freelancer submits a version for review, with an optional note. The client approves it (and can mark it the final version, which finishes the project) or requests changes. Each step is posted to the thread.

Not built yet: saving settings (the page is a mockup), password change, an inbox across all projects, and invoices.

## Tech stack

- Python 3.12+ and Django 6.1
- Pillow (for image uploads)
- SQLite
- Plain HTML templates, modular CSS, and vanilla JavaScript. No frontend framework and no build step.

## Getting started

```bash
git clone <repo-url> workloop
cd workloop

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/ and sign up.

To try the whole flow, make two accounts (one freelancer and one client, for example in a normal and a private browser window). As the freelancer, create a project and connect the client by email. Then message each other and run a review.

To use the Django admin, create a superuser with `python manage.py createsuperuser` and go to `/admin/`.

### Running the tests

```bash
python manage.py test
```

## Project layout

```
workloop/      Project settings and root URLs
core/          Shared layout.html, base/forms/motion CSS, public landing page
accounts/      Custom User model (with a freelancer/client role), sign up, log in, log out
dashboard/     Project and Message models, dashboard, project pages, review flow, project JS
```

Each app keeps its own templates at `<app>/templates/<app>/` and its own static files at `<app>/static/<app>/`. CSS is split per page; `core/static/core/css/base.css` holds the shared design tokens.

## URLs

| Path | What it is |
| --- | --- |
| `/` | Landing page |
| `/accounts/register/`, `/accounts/login/`, `/accounts/logout/` | Auth (logout is POST only) |
| `/dashboard/` | Dashboard |
| `/dashboard/create/` | New project (freelancers only) |
| `/dashboard/view_projects/` | Your projects |
| `/dashboard/projects/<id>/` | One project, its messages and its review status |
| `/dashboard/settings` | Settings (UI only for now) |

JSON endpoints, all POST only, used by `dashboard/static/dashboard/js/projectFeatures.js`:

| Path | What it does |
| --- | --- |
| `/dashboard/projects/send_message` | Send a message, with an optional image (FormData) |
| `/dashboard/projects/connect_client` | Add a client to a project by email |
| `/dashboard/projects/submit_review` | Freelancer submits the project for review |
| `/dashboard/projects/approve` | Client approves or requests changes |

They return JSON errors: 400 for bad input, 404 when the project isn't yours, 405 for the wrong method.

## Running it in production

This repo is set up for local development only. Before deploying it anywhere:

- Set a new `SECRET_KEY` from an environment variable. The key in `workloop/settings.py` is public and must not be used.
- Turn `DEBUG` off and set `ALLOWED_HOSTS`.
- Serve static files (`collectstatic`) and uploaded media from a real web server or storage. Uploaded images are served by Django only while `DEBUG` is on, and they aren't access-controlled.
- Configure a real email backend. Emails are printed to the console.

`TIME_ZONE` is set to `America/Denver`. Dates are stored in UTC and shown in that time zone.

## License

Workloop is source-available under the [PolyForm Noncommercial License 1.0.0](LICENSE). You can use, study, change and share it for any noncommercial purpose. You can't use it to make money, for example by selling it or running it as a paid service. For commercial use, contact the author.
