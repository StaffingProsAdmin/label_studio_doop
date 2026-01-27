# Label Studio RBAC System - Startup Guide
## Complete Instructions for Starting Services and Testing Roles

---

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Starting Services](#starting-services)
3. [Creating Test Users](#creating-test-users)
4. [Testing Login with Different Roles](#testing-login-with-different-roles)
5. [Quick Reference Commands](#quick-reference-commands)

---

## Prerequisites

Before starting, ensure you have:

```bash
# Check Python version (needs 3.8+)
python --version

# Check Node.js version (needs 14+)
node --version

# Check if poetry is installed
poetry --version

# Check if yarn is installed
yarn --version
```

---

## Starting Services

### Step 1: Install Python Dependencies

```bash
cd label_studio

# Install core dependencies with poetry
poetry install

# Install LiDAR-specific packages (using pip to avoid Poetry format issues)
poetry run pip install open3d laspy
```

### Step 2: Install Frontend Dependencies

```bash
cd web

# Install all frontend dependencies
yarn install

# Install Three.js for LiDAR 3D viewer
yarn add three
```

### Step 3: Apply Database Migrations

```bash
cd label_studio

# Apply RBAC migration
python manage.py migrate core 0004

# Apply Workflow migration
python manage.py migrate core 0005

# Apply Analytics migration
python manage.py migrate core 0006

# Verify all migrations are applied
python manage.py showmigrations
```

**Expected Output:**
```
core
 [X] 0001_initial
 [X] 0002_add_organization_...
 [X] 0003_add_project_...
 [X] 0004_add_rbac_system
 [X] 0005_add_workflow_system
 [X] 0006_add_analytics_system
```

### Step 4: Create Superuser (Admin)

```bash
cd label_studio

# Create admin user
python manage.py createsuperuser
```

**Example prompts:**
```
Username: admin
Email: admin@example.com
Password: admin123
Password (again): admin123
Superuser created successfully.
```

### Step 5: Start Backend Server

Open **Terminal 1**:

```bash
cd label_studio

# Start Django development server
python manage.py runserver
```

**Backend will be available at:** http://localhost:8000

**Expected output:**
```
Starting development server at http://127.0.0.1:8000/
Quit the server with CONTROL-C.
```

### Step 6: Start Frontend Server

Open **Terminal 2**:

```bash
cd web

# Start React development server
yarn start
```

**Frontend will be available at:** http://localhost:3000

**Expected output:**
```
Starting the development server...
Compiled successfully!
Local: http://localhost:3000/
```

---

## Creating Test Users

### Method 1: Using Django Shell (Recommended)

Open **Terminal 3**:

```bash
cd label_studio

# Open Django shell
python manage.py shell
```

Then copy and paste this script:

```python
from django.contrib.auth import get_user_model
from label_studio.core.models.rbac import Role, FreePool
User = get_user_model()

# Ensure roles exist
admin_role, _ = Role.objects.get_or_create(
    name='admin',
    defaults={'description': 'Full platform control'}
)
pm_role, _ = Role.objects.get_or_create(
    name='project_manager',
    defaults={'description': 'Final approval, team management'}
)
tl_role, _ = Role.objects.get_or_create(
    name='team_lead',
    defaults={'description': 'First review stage'}
)
annotator_role, _ = Role.objects.get_or_create(
    name='annotator',
    defaults={'description': 'Task annotation only'}
)

# Create Project Manager
pm_user = User.objects.create_user(
    username='project_manager',
    email='pm@example.com',
    password='pm123',
    first_name='Jane',
    last_name='Smith'
)
pm_user.role = pm_role
pm_user.skills = ['LiDAR', '3D Annotation']
pm_user.pay_rate = 35.0
pm_user.rate_type = 'hourly'
pm_user.availability = 'full-time'
pm_user.phone = '+1234567890'
pm_user.location = 'USA'
pm_user.save()

# Create Team Lead
tl_user = User.objects.create_user(
    username='team_lead',
    email='tl@example.com',
    password='tl123',
    first_name='Bob',
    last_name='Johnson'
)
tl_user.role = tl_role
tl_user.skills = ['LiDAR', 'Segmentation']
tl_user.pay_rate = 25.0
tl_user.rate_type = 'hourly'
tl_user.availability = 'part-time'
tl_user.phone = '+0987654321'
tl_user.location = 'India'
tl_user.save()

# Create Annotator
annotator_user = User.objects.create_user(
    username='annotator',
    email='annotator@example.com',
    password='annotator123',
    first_name='John',
    last_name='Doe'
)
annotator_user.role = annotator_role
annotator_user.skills = ['LiDAR', 'Tracking']
annotator_user.pay_rate = 15.0
annotator_user.rate_type = 'hourly'
annotator_user.availability = 'freelance'
annotator_user.phone = '+1555555555'
annotator_user.location = 'Canada'
annotator_user.save()

# Add users to free pool
FreePool.objects.create(
    user=pm_user,
    is_available=True,
    skills=pm_user.skills,
    pay_rate=pm_user.pay_rate
)
FreePool.objects.create(
    user=tl_user,
    is_available=True,
    skills=tl_user.skills,
    pay_rate=tl_user.pay_rate
)
FreePool.objects.create(
    user=annotator_user,
    is_available=True,
    skills=annotator_user.skills,
    pay_rate=annotator_user.pay_rate
)

print("=" * 50)
print("Users created successfully!")
print("=" * 50)
print(f"Admin: admin / admin123")
print(f"Project Manager: project_manager / pm123")
print(f"Team Lead: team_lead / tl123")
print(f"Annotator: annotator / annotator123")
print("=" * 50)
```

Press **Ctrl+D** to exit the Django shell.

### Method 2: Using CSV Bulk Upload

If you prefer CSV upload, create a file `users.csv`:

```csv
name,email,username,password,role,skills,pay_rate,rate_type,availability,phone,location
Jane Smith,jane@example.com,jane_smith,jane123,project_manager,"LiDAR,3D Annotation",35,hourly,full-time,+1234567890,USA
Bob Johnson,bob@example.com,bob_johnson,bob123,team_lead,"LiDAR,Segmentation",25,hourly,part-time,+0987654321,India
John Doe,john@example.com,john_doe,john123,annotator,"LiDAR,Tracking",15,hourly,freelance,+1555555555,Canada
Alice Williams,alice@example.com,alice_williams,alice123,annotator,"3D,Segmentation",18,hourly,full-time,+1444444444,UK
```

Then use the API endpoint (requires frontend to be running):

```bash
curl -X POST http://localhost:8000/api/rbac/users/bulk_upload/ \
  -H "Authorization: Token YOUR_ADMIN_TOKEN" \
  -F "file=@users.csv"
```

---

## Testing Login with Different Roles

### Test 1: Admin Login

1. Open browser: http://localhost:3000
2. Click **Login**
3. Enter credentials:
   - **Username:** `admin`
   - **Password:** `admin123`
4. Click **Sign In**

**Verify you can:**
- ✅ Access all menus
- ✅ Create new projects
- ✅ Manage users
- ✅ View admin dashboard
- ✅ Assign Project Managers to projects

### Test 2: Project Manager Login

1. Logout or open **Incognito Window**
2. Navigate to: http://localhost:3000
3. Login with:
   - **Username:** `project_manager`
   - **Password:** `pm123`

**Verify you can:**
- ✅ View project manager dashboard
- ✅ Add users from free pool to projects
- ✅ Promote/demote users between Team Lead and Annotator
- ✅ Review tasks (T2 review level)
- ✅ Skip T1 review and directly approve tasks
- ✅ View team analytics and cost tracking

**Verify you CANNOT:**
- ❌ Create new projects
- ❌ Access admin dashboard
- ❌ Manage users outside their projects

### Test 3: Team Lead Login

1. Logout or open **Incognito Window**
2. Navigate to: http://localhost:3000
3. Login with:
   - **Username:** `team_lead`
   - **Password:** `tl123`

**Verify you can:**
- ✅ View team lead dashboard
- ✅ Review tasks (T1 review level)
- ✅ Approve tasks (send to T2)
- ✅ Reject tasks with feedback (send back to annotator)
- ✅ View annotator performance metrics
- ✅ Annotate assigned tasks

**Verify you CANNOT:**
- ❌ Skip review stages
- ❌ Directly approve to delivery
- ❌ Create projects
- ❌ Manage users

### Test 4: Annotator Login

1. Logout or open **Incognito Window**
2. Navigate to: http://localhost:3000
3. Login with:
   - **Username:** `annotator`
   - **Password:** `annotator123`

**Verify you can:**
- ✅ View annotator dashboard
- ✅ Annotate assigned tasks
- ✅ Submit tasks for review
- ✅ View personal statistics
- ✅ View feedback history

**Verify you CANNOT:**
- ❌ Review other users' work
- ❌ Approve/reject tasks
- ❌ Assign tasks
- ❌ Create projects
- ❌ Access admin or PM dashboards

---

## Quick Reference Commands

### Start All Services (One Terminal)

```bash
# Start backend and frontend in background
cd label_studio && python manage.py runserver &
cd ../web && yarn start
```

### Stop Services

```bash
# Kill backend
pkill -f "python manage.py runserver"

# Kill frontend
pkill -f "yarn start"

# Or press Ctrl+C in each terminal
```

### Create New User Programmatically

```python
from django.contrib.auth import get_user_model
from label_studio.core.models.rbac import Role, FreePool

User = get_user_model()
role = Role.objects.get(name='project_manager')

user = User.objects.create_user(
    username='new_user',
    email='new@example.com',
    password='password123',
    first_name='New',
    last_name='User'
)
user.role = role
user.skills = ['LiDAR', 'Tracking']
user.pay_rate = 20.0
user.save()

# Add to free pool
FreePool.objects.create(
    user=user,
    is_available=True,
    skills=user.skills,
    pay_rate=user.pay_rate
)
```

### Change User Role

```python
from django.contrib.auth import get_user_model
from label_studio.core.models.rbac import Role

User = get_user_model()
user = User.objects.get(username='annotator')
new_role = Role.objects.get(name='team_lead')

user.role = new_role
user.save()
print(f"User {user.username} is now {new_role.name}")
```

### View All Users and Roles

```python
from django.contrib.auth import get_user_model
from label_studio.core.models.rbac import Role

User = get_user_model()

print("All Users:")
print("-" * 50)
for user in User.objects.all():
    print(f"Username: {user.username}")
    print(f"Email: {user.email}")
    print(f"Role: {user.role.name if user.role else 'None'}")
    print(f"Skills: {user.skills}")
    print(f"Pay Rate: ${user.pay_rate}")
    print("-" * 50)
```

### Reset Database (Start Fresh)

```bash
cd label_studio

# Delete SQLite database
rm label_studio.sqlite3

# Re-run all migrations
python manage.py migrate

# Recreate superuser
python manage.py createsuperuser
```

---

## Testing Workflow Transitions

### Complete Workflow Test

1. **Annotator:**
   - Login as `annotator`
   - Create annotation on a task
   - Submit for T1 review
   - Check task status: `SUBMITTED_FOR_T1_REVIEW`

2. **Team Lead:**
   - Login as `team_lead`
   - View review queue
   - **Option A:** Approve task → Status: `SUBMITTED_FOR_T2_REVIEW`
   - **Option B:** Reject with feedback → Status: `ASSIGNED_TO_ANNOTATOR`

3. **Project Manager:**
   - Login as `project_manager`
   - View review queue
   - **Option A:** Approve task → Status: `DELIVERED`
   - **Option B:** Skip T1 review → Status: `DELIVERED`
   - **Option C:** Reject with feedback → Status: `ASSIGNED_TO_ANNOTATOR`

### Check Task History

```python
from label_studio.core.models.workflow import WorkflowHistory
from label_studio.tasks.models import Task

task = Task.objects.get(id=1)
history = WorkflowHistory.objects.filter(task=task).order_by('-timestamp')

print("Task Workflow History:")
for h in history:
    print(f"{h.timestamp}: {h.changed_by} - {h.from_stage} → {h.to_stage}")
```

---

## Troubleshooting

### Issue: "No module named 'label_studio.lidar'"

**Solution:**
```bash
# Verify files exist
ls label_studio/lidar/__init__.py
ls label_studio/lidar/apps.py

# Restart Django server
```

### Issue: Migrations not applying

**Solution:**
```bash
cd label_studio

# Fake initial migrations if needed
python manage.py migrate --fake-initial

# Or reset and re-migrate
rm label_studio.sqlite3
python manage.py migrate
```

### Issue: Permission denied on API

**Solution:**
```python
# Check if user has role
from django.contrib.auth import get_user_model
User = get_user_model()
user = User.objects.get(username='admin')
print(f"Role: {user.role}")

# If None, assign role
from label_studio.core.models.rbac import Role
user.role = Role.objects.get(name='admin')
user.save()
```

### Issue: Frontend can't connect to backend

**Solution:**
```bash
# Check backend is running
curl http://localhost:8000/api/

# Check CORS settings in label_studio/core/settings/base.py
# Should have:
# CORS_ALLOW_ALL_ORIGINS = True
```

---

## Next Steps

1. **Create a test project** with Admin user
2. **Add users to project** using Project Manager
3. **Import sample tasks** for annotation
4. **Test workflow transitions** with all roles
5. **Review analytics dashboards** for each role
6. **Test LiDAR features** if you have point cloud data

---

## Support

For detailed documentation, see:
- [IMPLEMENTATION_DEPLOYMENT_GUIDE.md](./IMPLEMENTATION_DEPLOYMENT_GUIDE.md)
- [RBAC_IMPLEMENTATION_SUMMARY.md](./RBAC_IMPLEMENTATION_SUMMARY.md)
- [FINAL_IMPLEMENTATION_SUMMARY.md](./FINAL_IMPLEMENTATION_SUMMARY.md)

---

**Version:** 1.0.0
**Last Updated:** January 26, 2026