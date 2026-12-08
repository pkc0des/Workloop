# Bugs and cleanup (from review on 2026-12-07)

Fixed today: revenue is now year-to-date (`created_at__year`), and `Sum(..., default=0)` means new users no longer see a bare `$`.

## Bugs

### 1. JSON endpoints can return HTML errors, which breaks `response.json()` in the JS
- **dashboard/views.py:99**: `data = json.loads(request.body)` in `connect_client`. An empty or broken body causes a 500 HTML page.
- **dashboard/views.py:103**: `get_object_or_404(Project, pk=project_id, owner=request.user)`. A bad id returns an HTML 404.
- **dashboard/views.py:123**: `data = json.loads(request.body)` in `send_message`. Same problem as line 99.
- **dashboard/views.py:126**: `get_object_or_404(Project, Q(owner=...) | Q(client=...), pk=project_id)`. Same problem as line 103.
- Hint: use `try/except json.JSONDecodeError` around `json.loads`. For the lookup, use `.filter(...).first()` and return your own `JsonResponse(..., status=404)`, the way line 107 already does for the client.

### 2. Wrong status code for a wrong HTTP method
- **dashboard/views.py:121**: `send_message` returns `status=400`. It should be `405`, matching `connect_client` at line 115.

## Cleanup

### 3. Unused imports and helper
- **dashboard/views.py:4**: `HttpResponseRedirect` is never used.
- **dashboard/views.py:5**: `from django.urls import reverse` is never used.
- **dashboard/utils.py:22-23**: `get_one_year_ago()` is no longer called. Delete it.
- **dashboard/utils.py:1**: `from datetime import timedelta` is only used by `get_one_year_ago`. Delete it along with that function.

### 4. Role compared in two different styles
- **dashboard/views.py:19, 41, 67, 81**: these compare against the string `"client"`.
- **dashboard/views.py:107**: this uses `User.Role.CLIENT`. Pick one style; the enum fails loudly on typos.
- **dashboard/utils.py:26**: `(user.role).lower()`. The `.lower()` isn't needed because the stored values are already lowercase. `User` also has `is_client` and `is_freelancer` properties (accounts/models.py:18-24).

### 5. Duplicated if/else in `dashboard()`
- **dashboard/views.py:19-26**: the two branches differ only in `True`/`False`. Compute one boolean from `role` and call each helper once.

### 6. Leftover whitespace and a redundant `else` in `create_project()`
- **dashboard/views.py:44-46**: empty lines with stray indentation.
- **dashboard/views.py:54-57**: optional. The `else: return render(...)` could fall through to one final `render` that uses `form`.
