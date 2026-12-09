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

### ~~4. Role compared in two different styles~~ (FIXED 2026-12-08)
- All views now compare against `User.Role.CLIENT`. `get_role` returns `User.Role(user.role)`, which raises `ValueError` on a bad value instead of silently picking a role.

### 5. Duplicated if/else in `dashboard()`
- **dashboard/views.py:18-25**: the two branches differ only in `True`/`False`. Compute one boolean from `role` and call each helper once.

### 6. Leftover whitespace and a redundant `else` in `create_project()`
- **dashboard/views.py:44-45**: empty lines with stray indentation.
- **dashboard/views.py:53-56**: optional. The `else: return render(...)` could fall through to one final `render` that uses `form`.
