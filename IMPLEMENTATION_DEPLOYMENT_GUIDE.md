# Label Studio RBAC, Workflow, and Analytics System
## Complete Implementation and Deployment Guide

This guide provides step-by-step instructions to deploy the advanced RBAC, workflow, and analytics system for Label Studio.

---

## TABLE OF CONTENTS

1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Backend Deployment](#backend-deployment)
4. [Frontend Deployment](#frontend-deployment)
5. [Database Setup](#database-setup)
6. [Configuration](#configuration)
7. [Testing](#testing)
8. [Troubleshooting](#troubleshooting)

---

## OVERVIEW

This implementation adds:
- **Role-Based Access Control (RBAC)** with 4-tier hierarchy
- **Advanced Workflow System** with T1/T2 review stages
- **Analytics Dashboards** for all user roles
- **User Management** with bulk CSV upload
- **Task Routing** with feedback system

### Role Hierarchy
1. **Admin** - Full platform control
2. **Project Manager (T2 Reviewer)** - Final approval, team management
3. **Team Lead (T1 Reviewer)** - First review stage
4. **Annotator** - Task annotation only

---

## PREREQUISITES

### Required Software
- Python 3.9+
- Node.js 16+
- PostgreSQL 13+ (or SQLite for development)
- Redis (for async tasks)

### Required Python Packages
```bash
cd label_studio
poetry install
```

### Required Node Packages
```bash
cd web
yarn install
```

---

## BACKEND DEPLOYMENT

### Step 1: Apply Database Migrations

Run the migration files in order:

```bash
cd label_studio

# Apply RBAC system migration
python manage.py migrate 0004_add_rbac_system

# Apply Workflow system migration
python manage.py migrate 0005_add_workflow_system

# Apply Analytics system migration
python manage.py migrate 0006_add_analytics_system
```

### Step 2: Verify Model Registration

Check that all new models are registered:

```bash
python manage.py showmigrations
```

Expected output should include:
- `core.0004_add_rbac_system` - Applied
- `core.0005_add_workflow_system` - Applied
- `core.0006_add_analytics_system` - Applied

### Step 3: Create Superuser (Admin)

```bash
python manage.py createsuperuser
```

Follow prompts to create admin credentials.

### Step 4: Collect Static Files

```bash
python manage.py collectstatic
```

### Step 5: Run Django Server (Development)

```bash
python manage.py runserver
```

Backend will be available at: `http://localhost:8000`

---

## FRONTEND DEPLOYMENT

### Step 1: Verify API Service Files

Ensure these files exist in `web/apps/labelstudio/src/services/`:
- `rbacAPI.js`
- `workflowAPI.js`
- `analyticsAPI.js`

### Step 2: Verify Component Files

Ensure these directories and files exist:

**User Management:**
- `web/apps/labelstudio/src/pages/UserManagement/CreateUserForm.jsx`
- `web/apps/labelstudio/src/pages/UserManagement/BulkUpload.jsx`
- `web/apps/labelstudio/src/pages/UserManagement/UserList.jsx`

**Dashboards:**
- `web/apps/labelstudio/src/pages/Dashboards/AnnotatorDashboard.jsx`
- `web/apps/labelstudio/src/pages/Dashboards/TeamLeadDashboard.jsx`
- `web/apps/labelstudio/src/pages/Dashboards/ProjectManagerDashboard.jsx`
- `web/apps/labelstudio/src/pages/Dashboards/AdminDashboard.jsx`

**Workflow:**
- `web/apps/labelstudio/src/pages/Workflow/TaskQueue.jsx`
- `web/apps/labelstudio/src/pages/Workflow/ReviewQueue.jsx`

### Step 3: Install Frontend Dependencies

```bash
cd web
yarn install
```

### Step 4: Build Frontend (Production)

```bash
yarn build
```

### Step 5: Run Development Server

```bash
cd web/apps/labelstudio
yarn start
```

Frontend will be available at: `http://localhost:3000`

---

## DATABASE SETUP

### PostgreSQL (Production)

```sql
-- Create database
CREATE DATABASE labelstudio_rbac;

-- Grant permissions
GRANT ALL PRIVILEGES ON DATABASE labelstudio_rbac TO labelstudio_user;
```

### SQLite (Development)

SQLite is automatically created by Django. No setup needed.

---

## CONFIGURATION

### Django Settings (label_studio/core/settings/base.py)

Verify these settings are present:

```python
INSTALLED_APPS = [
    # ... existing apps ...
    'label_studio.core',
    'label_studio.users',
    'rest_framework',
    'rest_framework.authtoken',
]

# RBAC and Workflow are part of core app
```

### Environment Variables

Create `.env` file in project root:

```bash
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/labelstudio_rbac

# Redis (for async tasks)
REDIS_URL=redis://localhost:6379/0

# Security
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=localhost,127.0.0.1

# Email (optional)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
```

---

## TESTING

### Backend Tests

```bash
cd label_studio

# Run all tests
python manage.py test

# Run specific app tests
python manage.py test core
```

### Frontend Tests

```bash
cd web
yarn test
```

### Manual Testing Checklist

#### 1. Create Users
- [ ] Login as Admin
- [ ] Navigate to User Management
- [ ] Create a new Annotator
- [ ] Create a new Team Lead
- [ ] Create a new Project Manager
- [ ] Bulk upload users from CSV

#### 2. Test RBAC Permissions
- [ ] Admin can access all features
- [ ] Project Manager cannot create projects (only Admin can)
- [ ] Team Lead can review but cannot assign tasks
- [ ] Annotator can only annotate assigned tasks

#### 3. Test Workflow
- [ ] Annotator submits task → goes to T1 review
- [ ] Team Lead approves task → goes to T2 review
- [ ] Team Lead rejects task → returns to Annotator
- [ ] Project Manager approves task → marked as delivered
- [ ] Project Manager can skip T1 review
- [ ] Rejection includes feedback

#### 4. Test Dashboards
- [ ] Annotator dashboard shows personal stats
- [ ] Team Lead dashboard shows annotator performance
- [ ] Project Manager dashboard shows project metrics
- [ ] Admin dashboard shows platform-wide analytics

#### 5. Test User Management
- [ ] Change user role
- [ ] Filter users by role/availability
- [ ] Add user from free pool to project
- [ ] CSV upload validates and imports correctly

---

## TROUBLESHOOTING

### Issue: "RuntimeError: Model class doesn't declare an explicit app_label"

**Solution:**
All concrete models must have `app_label = 'core'` in Meta class:
```python
class MyModel(models.Model):
    class Meta:
        app_label = 'core'  # Required!
```

### Issue: Migrations not applying

**Solution:**
```bash
# Reset migrations (development only)
python manage.py migrate core zero
python manage.py migrate

# Or fake apply
python manage.py migrate core --fake
```

### Issue: Frontend API errors (CORS)

**Solution:**
Add to `label_studio/core/settings/base.py`:
```python
CORS_ALLOW_ALL_ORIGINS = True
# or specify origins:
CORS_ALLOWED_ORIGINS = ['http://localhost:3000']
```

### Issue: Permission denied on API calls

**Solution:**
Ensure user is authenticated and has correct role. Check middleware logs:
```bash
python manage.py runserver --verbosity=2
```

### Issue: "No module named 'label_studio.core'"

**Solution:**
Ensure `label_studio/` is in Python path:
```bash
export PYTHONPATH="${PYTHONPATH}:/path/to/label_studio"
```

### Issue: Frontend build fails

**Solution:**
```bash
cd web
rm -rf node_modules
yarn install
yarn build
```

---

## API ENDPOINTS

### RBAC API (`/api/rbac/`)
- `GET /users/` - List all users
- `POST /users/` - Create user
- `POST /users/{id}/change_role/` - Change user role
- `POST /users/bulk_upload/` - Bulk upload CSV
- `GET /memberships/by_project/` - Get project members
- `POST /memberships/` - Add user to project
- `GET /free_pool/` - Get free pool users

### Workflow API (`/api/workflow/`)
- `GET /tasks/my_queue/` - Get my task queue
- `POST /tasks/{id}/submit/` - Submit task
- `POST /tasks/{id}/approve/` - Approve task
- `POST /tasks/{id}/reject/` - Reject task
- `POST /tasks/{id}/skip_t1_review/` - Skip T1 review
- `POST /tasks/{id}/reassign/` - Reassign task
- `GET /reviews/my_reviews/` - Get my review queue

### Analytics API (`/api/analytics/`)
- `GET /annotator/my_dashboard/` - Annotator stats
- `GET /team_lead/my_dashboard/` - Team Lead stats
- `GET /project_manager/my_dashboard/` - Project Manager stats
- `GET /admin/platform_dashboard/` - Admin platform stats

---

## PERFORMANCE OPTIMIZATION

### Database Indexes

Ensure indexes exist on frequently queried fields:
- `tasks.current_stage`
- `tasks.assigned_to`
- `taskreviews.review_stage`
- `workflowhistory.task_id`

### Query Optimization

Use Django's `select_related` and `prefetch_related`:
```python
# Inefficient
tasks = Task.objects.all()
for task in tasks:
    print(task.project.title)

# Efficient
tasks = Task.objects.select_related('project').all()
for task in tasks:
    print(task.project.title)
```

### Caching

Enable Redis caching:
```python
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
    }
}
```

---

## SECURITY CONSIDERATIONS

1. **Never commit `.env` file** to version control
2. **Use strong passwords** for database and admin accounts
3. **Enable HTTPS** in production
4. **Regular backups** of database
5. **Audit logs** for all role changes
6. **Limit API rate** with Django REST Framework throttling

---

## NEXT STEPS

After successful deployment:

1. **Create initial users** for each role
2. **Create sample projects** to test workflow
3. **Configure email notifications** for task assignments
4. **Set up monitoring** (Prometheus, Grafana)
5. **Document user workflows** for your team
6. **Train users** on the new interface

---

## SUPPORT

For issues or questions:
- Check Label Studio documentation: https://labelstud.io/guide/
- Review implementation files in this repository
- Check Django REST Framework docs: https://www.django-rest-framework.org/
- Check React documentation: https://react.dev/

---

**Version:** 1.0.0
**Last Updated:** 2025-01-26
**Compatible with:** Label Studio v1.10.0+