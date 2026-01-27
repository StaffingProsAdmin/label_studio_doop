# Label Studio Server Startup Fix

## Summary

Fixed Label Studio server startup errors that prevented the application from running.

## Issues Resolved

### 1. RBAC Middleware Recursion Error
**Symptom:** `RecursionError: maximum recursion depth exceeded` when starting Django server

**Root Cause:** In `label_studio/core/middleware/rbac.py`, the `process_view` method was calling `get_response(request)` which triggered Django's middleware chain to re-execute `process_view`, creating infinite recursion.

**Fix:** Changed `process_view` to return `get_response(request)` instead of calling it recursively.

**Code Change:**
```python
# label_studio/core/middleware/rbac.py
def process_view(self, request, view_func, view_args, view_kwargs):
    # ... validation logic ...
    
    # FIXED: Return get_response() instead of calling it
    return get_response(request)
```

### 2. Frontend Build Failure
**Symptom:** Frontend build failing with `Cannot read properties of undefined (reading 'name')`

**Root Cause:** In `web/release.js`, line 10 attempted to read `parsedToml.project.name` but pyproject.toml uses Poetry format with `[tool.poetry]` section, not `[project]`.

**Fix:** Updated `web/release.js` to use correct path: `parsedToml.tool.poetry.name`

**Code Change:**
```javascript
// web/release.js (line 10)
// BEFORE:
const versionName = parsedToml.project.name;

// AFTER:
const versionName = parsedToml.tool.poetry.name;
```

### 3. Missing Frontend Build
**Symptom:** Frontend assets not available, login page showing errors

**Fix:** Ran proper build process:
```bash
cd web
yarn build  # Builds labelstudio app to web/dist/apps/labelstudio
```

### 4. Missing Django Static Files
**Symptom:** Django static files returning 404 errors

**Fix:** Ran collectstatic to gather all static files:
```bash
cd label_studio
source ../venv/bin/activate
python manage.py collectstatic --noinput
# Result: 334 static files copied to label_studio/core/static_build
```

## Verification Steps

### 1. Build Frontend
```bash
cd web
yarn build
```
Expected output: `Successfully ran target build for project labelstudio`

### 2. Collect Static Files
```bash
cd label_studio
source ../venv/bin/activate
python manage.py collectstatic --noinput
```
Expected output: `334 static files copied`

### 3. Start Server
```bash
cd label_studio
source ../venv/bin/activate
python manage.py runserver 0.0.0.0:8080
```

### 4. Verify Functionality

**Test 1: Server responding**
```bash
curl -I http://localhost:8080/
# Expected: HTTP/1.1 302 Found (redirect to login)
```

**Test 2: Login page loads**
```bash
curl -s -o /dev/null -w "%{http_code}" http://localhost:8080/user/login/
# Expected: 200
```

**Test 3: Frontend assets accessible**
```bash
curl -s -o /dev/null -w "%{http_code}" http://localhost:8080/react-app/703.js
# Expected: 200
```

**Test 4: Django static files**
```bash
curl -s -o /dev/null -w "%{http_code}" http://localhost:8080/static/fonts/roboto/roboto.css
# Expected: 200
```

## Important Notes

### Frontend Build Location
- Frontend builds to: `web/dist/apps/labelstudio/`
- Served via: `/react-app/` URL path
- Django setting: `REACT_APP_ROOT = os.path.join(BASE_DIR, '../../web/dist/apps/labelstudio')`

### Static Files Location
- Django static files: `label_studio/core/static_build/`
- Served via: `/static/` URL path
- Django setting: `STATIC_ROOT = os.path.join(BASE_DIR, 'static_build')`

### Editor Library
- Editor library builds to: `web/dist/libs/editor/`
- Served via: `/label-studio-frontend/` URL path
- Django setting: `EDITOR_ROOT = os.path.join(BASE_DIR, '../../web/dist/libs/editor')`

**Note:** In this setup, we only built the `labelstudio` app. If you need the editor library, you may need to build it separately or check if it's included in the labelstudio build.

## Files Modified

1. `label_studio/core/middleware/rbac.py` - Fixed recursion issue
2. `web/release.js` - Fixed pyproject.toml parsing path

## Additional Context

The original error manifested as:
- Infinite recursion during middleware loading
- Frontend build failures
- Missing static files (404 errors)
- Application unable to start

All issues have been resolved and the server now starts successfully and serves the application correctly.

## Quick Start Commands

```bash
# 1. Build frontend
cd web && yarn build && cd ..

# 2. Collect static files
cd label_studio && source ../venv/bin/activate && python manage.py collectstatic --noinput

# 3. Start server
cd label_studio && source ../venv/bin/activate && python manage.py runserver 0.0.0.0:8080
```

Access the application at: `http://localhost:8080`