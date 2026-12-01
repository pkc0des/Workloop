# Workloop

A platform that simplifies the workflow for freelancers: manage all their projects and talk to their clients in one place.

- **Stage:** validating the idea. Keep the UI simple and easy to change; don't polish features that may get cut.
- **Current scope:** basic auth (sign up, log in, log out) and a starting dashboard. Project management and client messaging come later.
- **Stack:** Django 6.1, SQLite, virtualenv at `.venv/`. Project package is `workloop/`.
- **Templates:** a folder in each app, namespaced as `<app>/templates/<app>/…`, found through `APP_DIRS`. There's no project-level templates folder.
- **CSS is split into modules, never one big file.** `core/static/core/css/base.css` holds the tokens, reset, buttons, nav and footer, and `core/layout.html` loads it on every page. Each page group gets its own file at `<app>/static/<app>/css/<name>.css`, loaded through `{% block extra_css %}`. Reuse the tokens in `base.css` instead of hard-coding colors.
- **Motion:** `core/static/core/css/motion.css` (loaded on every page) holds the page transitions (`@view-transition`), the `.reveal` scroll-in class, hover effects and the reduced-motion off switch. Animations are pure CSS only. Page-specific motion goes in a "Motion" section at the bottom of that page's CSS file.
- **Apps:** `core` holds the shared `layout.html` and the public landing page. `accounts` holds the custom user and the auth pages. `dashboard` holds the logged-in dashboard.

# Working rules for Claude

I'm learning Django (and DSA). I use AI for UI the way people do on real teams, and I own the backend myself.

## Division of labor
- **I own all backend:** views.py, models.py, urls.py, utils.py, forms, migrations, and **all JavaScript**.
- **Claude owns UI only:** files under `templates/` and `static/`: markup, CSS, basic template logic.
- Claude may change `{% url %}` tags in any template (layout.html too), but never urls.py.
- Never edit backend files or volunteer backend code: no unrequested routes, view functions, model changes or redirect rewrites.
- **Only exception:** when I explicitly ask you to fix a specific bug, you may give the backend fix for *that bug only*. No "while you're at it" changes.

## Template rules
- Allowed: `{% for %}`, `{% if %}`, comparisons, `{% url %}`, and display-only filters (`date`, `truncatechars`, `upper`, `linebreaksbr`).
- Not allowed: queries or computed values in templates. That means no `.count`, no `.all` on related sets, no `length` to count things, no `dictsort`/`dictsortreversed`/`first` to find a max, no `timeuntil`/`timesince`.
- Computed values (top bid, counts, time remaining, sorted lists) must come from the view as context variables.
- **No JavaScript at all:** no `<script>` tags, no JS files in static/. Interactive behavior has to be pure HTML/CSS, or you leave it for me.

## Missing backend dependencies
- If a UI piece depends on something that doesn't exist yet (a route name, a context variable, a model field), name it in one line and stop. Example: "this expects a route named `view_listing` taking the listing id". Don't write code for it.
- When you hand over UI, add a short **"What I left out for you"** list. For each item, explain in words only (never view code):
  - the backend dependency
  - what shape it needs to be (e.g. "a list of listing IDs")
  - which views must pass it
  - what happens if it's missing

## How to answer
- Give direct, ready-to-paste snippets that point at my actual files and lines, plus a brief explanation of why they work.
- Treat edits to my files as suggestions unless I ask you to apply them.

## Verify UI in a real browser
- After changing a template or CSS, render the page and look at a screenshot before calling it done. Checking that the template compiles isn't enough.
- How:
  - Use the Django test client with `force_login` on a throwaway user, inside `transaction.atomic()`, and raise at the end so the DB rolls back.
  - Save the HTML to scratch and rewrite `/static/` paths to `file://…/static/`.
  - Screenshot with headless Chrome: `--headless=new --window-size=1280,800 --screenshot=…`.
  - Headless Chrome won't go narrower than ~500px, so check mobile layouts at 520px or wider.
