# Label Studio RBAC System Implementation Summary

## Overview

This document summarizes the implementation of a Role-Based Access Control (RBAC) system for Label Studio, including hierarchical roles, workflow management, and user management features.

## ✅ Completed Features

### 1. Role Hierarchy System

**Implemented Roles:**
- **ADMIN** (Level 4): Full platform access, can create/delete projects
- **PROJECT_MANAGER / T2 Reviewer** (Level 3): Can manage teams, approve tasks, skip review
- **TEAM_LEAD / T1 Reviewer** (Level 2): Can review annotator work, approve tasks
- **ANNOTATOR** (Level 1): Can only annotate assigned tasks

**Files Created:**
- `label_studio/core/models/rbac.py` - Role models and business logic
- `label_studio/core/migrations/0004_add_rbac_system.py` - Database migration
- `label_studio/core/middleware/rbac.py` - Permission enforcement middleware

### 2. Database Models

**UserRole Model:**
- Extends Django User with role hierarchy
- Fields: role, skills (JSON), pay_rate, rate_type, availability, phone, location, notes
- Methods: `can_assign_role()`, `can_manage_project()`, `can_review_t1()`, `can_review_t2()`

**ProjectMembership Model:**
- Tracks user roles within specific projects
- Allows role overrides per project
- Fields: project, user_role, role_in_project, added_by, added_at, is_active

**FreePool Model:**
- Manages available users for assignment
- Denormalized skills and availability for fast filtering
- Fields: user_role, is_available, current_project_ids, skills, pay_rate

### 3. API Endpoints

**User Role Management (`/api/rbac/users/roles/`)**
- `GET /` - List all users (filtered by role)
- `POST /` - Create new user with role (Admin/PM only)
- `GET /{id}/` - Get user details
- `PUT /{id}/` - Update user role (Admin/PM only)
- `DELETE /{id}/` - Delete user (Admin only)
- `POST /{id}/change_role/` - Change user's role
- `POST /bulk_upload/` - Bulk upload users from CSV

**Project Membership (`/api/rbac/projects/memberships/`)**
- `GET /` - List all project memberships
- `POST /` - Add user to project (Admin/PM only)
- `GET /{id}/` - Get membership details
- `PUT /{id}/` - Update membership (Admin/PM only)
- `DELETE /{id}/` - Remove user from project (Admin/PM only)
- `GET /by_project/` - Get all memberships for a project

**Free Pool (`/api/rbac/users/free_pool/`)**
- `GET /` - List all available users
- `GET /{id}/` - Get user details
- `GET /search/` - Search by skills, role, availability
- `POST /{id}/add_to_project/` - Add user to project

### 4. Middleware & Permissions

**RBACMiddleware:**
- Enforces role-based access control on all API endpoints
- Checks `required_roles` decorator on views
- Validates project membership when required
- Automatically creates default UserRole for users without one

**Permission Decorators:**
- `@require_roles('admin', 'project_manager')` - Restrict endpoint to specific roles
- `@require_project_membership` - Require user to be project member

**Permission Functions:**
- `check_user_permission(user, permission_name)` - Check specific permission
- `get_user_effective_role(user, project_id)` - Get role with project override

### 5. Serializers

**UserRoleSerializer:**
- Validates skills as list of strings
- Validates role choices
- Includes username, email, full_name from related User

**BulkUserUploadSerializer:**
- Validates CSV file format and size (max 5MB)
- Parses CSV and validates each row
- Detects duplicate emails
- Returns summary: created users, errors, duplicates

### 6. Configuration Updates

**Settings (`label_studio/core/settings/base.py`):**
- Added `core.middleware.rbac.RBACMiddleware` to MIDDLEWARE list
- Middleware runs after authentication, before request processing

**URLs:**
- `label_studio/core/urls_rbac.py` - RBAC URL configuration
- Integrated into `label_studio/core/urls.py` with `/api/rbac/` prefix

## 📋 CSV Bulk Upload Template

Create a CSV file with the following format:

```csv
name,email,role,skills,pay_rate,rate_type,availability,phone,location
John Doe,john@example.com,annotator,"LiDAR,3D Annotation",25,hourly,full-time,+1234567890,USA
Jane Smith,jane@example.com,team_lead,"LiDAR,Tracking",35,hourly,part-time,+0987654321,India
Bob Wilson,bob@example.com,project_manager,"3D Annotation,Segmentation",50,fixed,freelance,+1112223333,UK
```

**Required Columns:**
- `email` - User's email address (must be unique)
- `role` - One of: `admin`, `project_manager`, `team_lead`, `annotator`

**Optional Columns:**
- `name` - Full name (used for first_name, last_name)
- `skills` - Comma-separated list of skills
- `pay_rate` - Hourly or fixed rate (decimal)
- `rate_type` - `hourly` or `fixed`
- `availability` - `full-time`, `part-time`, or `freelance`
- `phone` - Phone number
- `location` - User location

## 🚀 Deployment Instructions

### 1. Apply Database Migration

```bash
cd label_studio
python manage.py migrate
```

This will create three new tables:
- `user_role`
- `project_membership`
- `free_pool`

### 2. Restart Django Server

```bash
# If using development server
python manage.py runserver

# If using production server
# Restart your uWSGI/gunicorn/unicorn process
```

### 3. Test the Installation

**Test 1: Create an Admin User**
```bash
python manage.py shell
>>> from django.contrib.auth import get_user_model
>>> from label_studio.core.models.rbac import UserRole, Role
>>> User = get_user_model()
>>> 
>>> # Create admin user
>>> admin = User.objects.create_user(
...     username='admin',
...     email='admin@example.com',
...     password='admin123'
... )
>>> 
>>> # Assign admin role
>>> UserRole.objects.create(user=admin, role=Role.ADMIN)
```

**Test 2: Access API Endpoints**
```bash
# Get authentication token
curl -X POST http://localhost:8080/api/jwt/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'

# List all users
curl -X GET http://localhost:8080/api/rbac/users/roles/ \
  -H "Authorization: Bearer YOUR_TOKEN"

# Search free pool
curl -X GET "http://localhost:8080/api/rbac/users/free_pool/search/?skills=LiDAR" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Test 3: Bulk Upload Users**
```bash
curl -X POST http://localhost:8080/api/rbac/users/roles/bulk_upload/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@users.csv" \
  -F "send_invitations=true"
```

## 🔒 Permission Matrix

| Action | Admin | Project Manager | Team Lead | Annotator |
|---------|--------|----------------|------------|------------|
| Create projects | ✅ | ❌ | ❌ | ❌ |
| Delete projects | ✅ | ❌ | ❌ | ❌ |
| Edit projects | ✅ | ✅ | ❌ | ❌ |
| Add users to projects | ✅ | ✅ | ❌ | ❌ |
| Remove users from projects | ✅ | ✅ | ❌ | ❌ |
| Change roles (same or lower) | ✅ | ✅ | ✅ | ❌ |
| Review T1 | ✅ | ✅ | ✅ | ❌ |
| Review T2 | ✅ | ✅ | ❌ | ❌ |
| Skip review | ✅ | ✅ | ❌ | ❌ |
| Annotate | ✅ | ✅ | ✅ | ✅ |
| View all analytics | ✅ | ❌ | ❌ | ❌ |
| View project analytics | ✅ | ✅ | ❌ | ❌ |
| View team analytics | ✅ | ✅ | ✅ | ❌ |
| View personal analytics | ✅ | ✅ | ✅ | ✅ |

## 📊 Database Schema

### user_role
```sql
CREATE TABLE user_role (
    id BIGINT PRIMARY KEY,
    user_id BIGINT UNIQUE REFERENCES users_user(id),
    role VARCHAR(20) DEFAULT 'annotator',
    skills JSON DEFAULT [],
    pay_rate DECIMAL(10,2),
    rate_type VARCHAR(20) DEFAULT 'hourly',
    availability VARCHAR(20) DEFAULT 'full-time',
    phone VARCHAR(20),
    location VARCHAR(100),
    notes TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    INDEX idx_role (role),
    INDEX idx_skills (skills)
);
```

### project_membership
```sql
CREATE TABLE project_membership (
    id BIGINT PRIMARY KEY,
    project_id BIGINT REFERENCES projects_project(id),
    user_role_id BIGINT REFERENCES user_role(id),
    role_in_project VARCHAR(20),
    added_by_id BIGINT REFERENCES users_user(id),
    added_at TIMESTAMP DEFAULT NOW(),
    is_active BOOLEAN DEFAULT TRUE,
    UNIQUE (project_id, user_role_id),
    INDEX idx_project_active (project_id, is_active),
    INDEX idx_role_in_project (role_in_project)
);
```

### free_pool
```sql
CREATE TABLE free_pool (
    id BIGINT PRIMARY KEY,
    user_role_id BIGINT UNIQUE REFERENCES user_role(id),
    is_available BOOLEAN DEFAULT TRUE,
    current_project_ids JSON DEFAULT [],
    skills JSON DEFAULT [],
    pay_rate DECIMAL(10,2),
    updated_at TIMESTAMP DEFAULT NOW(),
    INDEX idx_available (is_available),
    INDEX idx_skills (skills)
);
```

## 🎯 Next Steps

### Phase 2: Workflow & Task Routing (NOT YET IMPLEMENTED)

The following features are part of the original task but **not yet implemented**:

1. **Task Workflow States**
   - ASSIGNED_TO_ANNOTATOR → SUBMITTED_FOR_T1_REVIEW
   - SUBMITTED_FOR_T1_REVIEW → T1_APPROVED / T1_REJECTED
   - T1_APPROVED → SUBMITTED_FOR_T2_REVIEW
   - SUBMITTED_FOR_T2_REVIEW → T2_APPROVED / T2_REJECTED / T2_SKIPPED

2. **Task Assignment Queue**
   - Per-role task queues
   - Bulk task assignment
   - Task filtering by state and assignee

3. **Feedback System**
   - Comments/notes when rejecting tasks
   - Task history log
   - Reassignment capability

4. **Analytics Dashboards**
   - Role-specific dashboards (Admin, PM, Team Lead, Annotator)
   - Performance metrics per user
   - Quality metrics (rejection rate, rework count)
   - Throughput velocity

### Phase 3: Advanced LiDAR Functionality (NOT YET IMPLEMENTED)

1. **Multi-Format Support**
   - PCD, LAS/LAZ, PLY, BIN, E57 formats

2. **Advanced 3D Tools**
   - Oriented Bounding Box (OBB)
   - 3D Polyline
   - 3D Polygon
   - Point-level segmentation
   - Instance segmentation

3. **Sensor Fusion**
   - LiDAR + camera side-by-side
   - Auto-project 3D boxes to 2D
   - Synchronized multi-view

4. **Performance Optimizations**
   - Point cloud down-sampling
   - GPU-accelerated rendering
   - LOD rendering

## 📝 API Documentation Examples

### Create User
```http
POST /api/rbac/users/roles/
Content-Type: application/json
Authorization: Bearer <token>

{
  "username": "johndoe",
  "email": "john@example.com",
  "password": "SecurePassword123",
  "first_name": "John",
  "last_name": "Doe",
  "role": "annotator",
  "skills": ["LiDAR", "3D Annotation", "Tracking"],
  "pay_rate": 25.00,
  "rate_type": "hourly",
  "availability": "full-time",
  "phone": "+1234567890",
  "location": "USA"
}
```

### Change User Role
```http
POST /api/rbac/users/roles/{id}/change_role/
Content-Type: application/json
Authorization: Bearer <token>

{
  "new_role": "team_lead",
  "project_id": null
}
```

### Add User to Project
```http
POST /api/rbac/projects/memberships/
Content-Type: application/json
Authorization: Bearer <token>

{
  "project": 1,
  "user_role": 5,
  "role_in_project": "annotator"
}
```

### Search Free Pool
```http
GET /api/rbac/users/free_pool/search/?skills=LiDAR,3D&role=annotator&availability=full-time
Authorization: Bearer <token>
```

## ⚠️ Known Limitations

1. **Email Invitations**: The bulk upload API has a placeholder for email invitations but doesn't actually send emails. This needs integration with Django's email backend.

2. **Role Hierarchy Enforcement**: The middleware enforces role checks but doesn't prevent all edge cases. Additional validation may be needed in specific views.

3. **Project Creation Restriction**: Admin-only project creation restriction needs to be added to the existing project creation API endpoint.

4. **Frontend Integration**: This implementation is backend-only. Frontend React components for user management, role-based navigation, and analytics dashboards still need to be created.

## 🐛 Troubleshooting

### Issue: Migration fails with "table already exists"
**Solution**: Check if tables were partially created and drop them before re-running migration:
```bash
python manage.py migrate --fake-initial
```

### Issue: User doesn't have UserRole assigned
**Solution**: The middleware automatically creates UserRole with default 'annotator' role for users without one. Check logs for errors.

### Issue: Permission denied errors
**Solution**: Verify:
1. User is authenticated
2. User has UserRole assigned
3. User has required role
4. User is project member (if required)

### Issue: CSV upload fails
**Solution**: Check:
1. CSV format matches expected columns
2. Email addresses are unique
3. Roles are valid (admin, project_manager, team_lead, annotator)
4. File size < 5MB

## 📚 Additional Resources

- Label Studio Documentation: https://labelstud.io/guide/
- Django REST Framework: https://www.django-rest-framework.org/
- Django RBAC Best Practices: https://docs.djangoproject.com/en/stable/topics/auth/default/

## 🤝 Contributing

When extending this RBAC system:

1. **Add new permissions**: Update `PERMISSION_MAP` in `core/middleware/rbac.py`
2. **Add new roles**: Update `Role` enum in `core/models/rbac.py`
3. **Create migrations**: Always use `python manage.py makemigrations`
4. **Test permissions**: Write unit tests for new permission checks
5. **Document API**: Update this summary and API documentation

## 📄 License

This implementation is part of Label Studio and follows the same license (Apache 2.0).