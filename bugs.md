# Bugs and cleanup (from review on 2026-12-07)

Fixed today: revenue is now year-to-date (`created_at__year`), and `Sum(..., default=0)` means new users no longer see a bare `$`.

## Bugs

### ~~1. JSON endpoints can return HTML errors, which breaks `response.json()` in the JS~~ (FIXED 2026-12-08)
- Both `connect_client` and `send_message` now wrap `json.loads` in `try/except json.JSONDecodeError` (returns 400) and look up the project with `.filter(...).first()` plus a `None` check (returns 404).

### ~~2. Wrong status code for a wrong HTTP method~~ (FIXED 2026-12-08)
- `send_message` now returns 405 for a non-POST request, matching `connect_client`.

## Cleanup

### ~~3. Unused imports and helper~~ (FIXED 2026-12-08)
- Removed `HttpResponseRedirect` and `reverse` from views.py, and `get_one_year_ago` and `timedelta` from utils.py.

### 4. Role compared in two different styles
- **dashboard/views.py:18, 40, 66, 80**: these compare against the string `"client"`.
- **dashboard/views.py:113**: this uses `User.Role.CLIENT`. Pick one style; the enum fails loudly on typos.
- **dashboard/utils.py:22**: `(user.role).lower()`. The `.lower()` isn't needed because the stored values are already lowercase. `User` also has `is_client` and `is_freelancer` properties (accounts/models.py:18-24).

### 5. Duplicated if/else in `dashboard()`
- **dashboard/views.py:18-25**: the two branches differ only in `True`/`False`. Compute one boolean from `role` and call each helper once.

### 6. Leftover whitespace and a redundant `else` in `create_project()`
- **dashboard/views.py:44-45**: empty lines with stray indentation.
- **dashboard/views.py:53-56**: optional. The `else: return render(...)` could fall through to one final `render` that uses `form`.
