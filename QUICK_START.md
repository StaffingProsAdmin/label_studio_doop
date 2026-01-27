# Label Studio RBAC System - Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Option 1: Automated Setup (Recommended)

```bash
# Run the automated setup script
./setup_and_start.sh
```

This will:
- ✅ Install all dependencies
- ✅ Apply database migrations
- ✅ Prompt you to create superuser
- ✅ Prompt you to create test users
- ✅ Optionally start services

### Option 2: Manual Setup

```bash
# 1. Install Python dependencies
cd label_studio
poetry install

# Install LiDAR packages (using pip to avoid Poetry format issues)
poetry run pip install open3d laspy

# 2. Install frontend dependencies
cd ../web
yarn install
yarn add three

# 3. Apply migrations
cd ../label_studio
python manage.py migrate core 0004
python manage.py migrate core 0005
python manage.py migrate core 0006

# 4. Create superuser
python manage.py createsuperuser

# 5. Start services
./start_services.sh
```

---

## 📝 Test User Credentials

| Role | Username | Password | Email |
|-------|-----------|------------|--------|
| **Admin** | `admin` | `admin123` | admin@example.com |
| **Project Manager** | `project_manager` | `pm123` | pm@example.com |
| **Team Lead** | `team_lead` | `tl123` | tl@example.com |
| **Annotator** | `annotator` | `annotator123` | annotator@example.com |

---

## 🌐 Access Points

- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000
- **API Documentation:** http://localhost:8000/api/schema/

---

## 🛠️ Common Commands

### Start Services
```bash
./start_services.sh
```

### Stop Services
```bash
./stop_services.sh
```

### View Logs
```bash
# Backend logs
tail -f /tmp/label_studio_backend.log

# Frontend logs
tail -f /tmp/label_studio_frontend.log
```

### Create New User (Django Shell)
```bash
cd label_studio
python manage.py shell

# Then run:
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

FreePool.objects.create(
    user=user,
    is_available=True,
    skills=user.skills,
    pay_rate=user.pay_rate
)
```

### Change User Role
```bash
cd label_studio
python manage.py shell

# Then run:
from django.contrib.auth import get_user_model
from label_studio.core.models.rbac import Role

User = get_user_model()
user = User.objects.get(username='annotator')
new_role = Role.objects.get(name='team_lead')
user.role = new_role
user.save()
```

---

## 🧪 Testing Checklist

### ✅ Admin Login
- [ ] Login as `admin` / `admin123`
- [ ] Can create new projects
- [ ] Can manage users
- [ ] Can view admin dashboard
- [ ] Can assign Project Managers

### ✅ Project Manager Login
- [ ] Login as `project_manager` / `pm123`
- [ ] Can view PM dashboard
- [ ] Can add users from free pool
- [ ] Can review tasks (T2 level)
- [ ] Can skip T1 review
- [ ] Can view cost tracking
- [ ] Cannot create projects

### ✅ Team Lead Login
- [ ] Login as `team_lead` / `tl123`
- [ ] Can view TL dashboard
- [ ] Can review tasks (T1 level)
- [ ] Can approve/reject with feedback
- [ ] Can view annotator metrics
- [ ] Cannot skip review stages

### ✅ Annotator Login
- [ ] Login as `annotator` / `annotator123`
- [ ] Can view annotator dashboard
- [ ] Can annotate assigned tasks
- [ ] Can submit for review
- [ ] Can view personal stats
- [ ] Cannot review others' work

---

## 🔄 Workflow Test

1. **Annotator** → Annotate task → Submit for T1 review
2. **Team Lead** → Review task → Approve or Reject with feedback
3. **Project Manager** → Review task → Approve, Skip, or Reject

---

## 📚 Documentation

- **STARTUP_GUIDE.md** - Complete setup and testing guide
- **IMPLEMENTATION_DEPLOYMENT_GUIDE.md** - Detailed deployment instructions
- **RBAC_IMPLEMENTATION_SUMMARY.md** - RBAC feature details
- **FINAL_IMPLEMENTATION_SUMMARY.md** - Complete feature overview

---

## 🐛 Troubleshooting

### Services won't start
```bash
# Check if ports are in use
lsof -i :8000
lsof -i :3000

# Kill processes
pkill -f "python manage.py runserver"
pkill -f "yarn start"
```

### Database errors
```bash
# Reset database
cd label_studio
rm label_studio.sqlite3
python manage.py migrate
python manage.py createsuperuser
```

### Import errors
```bash
# Reinstall dependencies
cd label_studio
poetry install
cd ../web
yarn install
```

---

## 📞 Support

For detailed help, see:
- [STARTUP_GUIDE.md](./STARTUP_GUIDE.md) - Complete guide
- [IMPLEMENTATION_DEPLOYMENT_GUIDE.md](./IMPLEMENTATION_DEPLOYMENT_GUIDE.md) - Deployment
- [FINAL_IMPLEMENTATION_SUMMARY.md](./FINAL_IMPLEMENTATION_SUMMARY.md) - Overview

---

**Version:** 1.0.0  
**Last Updated:** January 26, 2026