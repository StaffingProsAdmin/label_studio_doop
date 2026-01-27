# Label Studio RBAC System - Complete Startup Guide

## 🎯 What You'll Get

A complete Role-Based Access Control (RBAC) system for Label Studio with:

- ✅ **4-tier role hierarchy** (Admin, Project Manager, Team Lead, Annotator)
- ✅ **Advanced workflow** with T1/T2 review stages
- ✅ **Role-based analytics dashboards**
- ✅ **User management** with bulk CSV upload
- ✅ **Free-pool management**
- ✅ **LiDAR point cloud processing**

---

## 🚀 Quick Start (5 Minutes)

### Automated Setup (Recommended)

```bash
# Run the automated setup script
./setup_and_start.sh
```

This script will:
1. Install Python dependencies (poetry)
2. Install frontend dependencies (yarn)
3. Apply database migrations
4. Prompt you to create superuser
5. Prompt you to create test users
6. Optionally start services

### Manual Setup

See [QUICK_START.md](./QUICK_START.md) for detailed manual setup instructions.

---

## 📁 Documentation Files

| File | Description |
|------|-------------|
| **QUICK_START.md** | ⚡ Quick start guide (5 min setup) |
| **STARTUP_GUIDE.md** | 📖 Complete setup and testing guide |
| **IMPLEMENTATION_DEPLOYMENT_GUIDE.md** | 🚢 Deployment instructions |
| **RBAC_IMPLEMENTATION_SUMMARY.md** | 👥 RBAC feature details |
| **FINAL_IMPLEMENTATION_SUMMARY.md** | 📊 Complete feature overview |

---

## 🛠️ Scripts

| Script | Description | Usage |
|--------|-------------|---------|
| **setup_and_start.sh** | Automated setup + optional service start | `./setup_and_start.sh` |
| **start_services.sh** | Start backend + frontend | `./start_services.sh` |
| **stop_services.sh** | Stop all services | `./stop_services.sh` |

---

## 👥 Test Users

All created with default passwords for testing:

| Role | Username | Password | Capabilities |
|-------|-----------|------------|---------------|
| **Admin** | `admin` | `admin123` | Full platform control, create projects |
| **Project Manager** | `project_manager` | `pm123` | Final approval, team management |
| **Team Lead** | `team_lead` | `tl123` | First review, team oversight |
| **Annotator** | `annotator` | `annotator123` | Task annotation only |

---

## 🌐 Access Points

Once services are running:

- **Frontend UI:** http://localhost:3000
- **Backend API:** http://localhost:8000
- **API Docs:** http://localhost:8000/api/schema/
- **Admin Panel:** http://localhost:8000/admin/

---

## 📝 Quick Commands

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
# Backend
tail -f /tmp/label_studio_backend.log

# Frontend
tail -f /tmp/label_studio_frontend.log
```

### Create User via Django Shell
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

---

## ✅ Testing Checklist

### 1. Admin Login
- [ ] Navigate to http://localhost:3000
- [ ] Login with `admin` / `admin123`
- [ ] Can create new projects
- [ ] Can manage users
- [ ] Can view admin dashboard

### 2. Project Manager Login
- [ ] Logout or open incognito
- [ ] Login with `project_manager` / `pm123`
- [ ] Can view PM dashboard
- [ ] Can add users from free pool
- [ ] Can review tasks (T2 level)
- [ ] Can skip T1 review
- [ ] Cannot create projects

### 3. Team Lead Login
- [ ] Logout or open incognito
- [ ] Login with `team_lead` / `tl123`
- [ ] Can view TL dashboard
- [ ] Can review tasks (T1 level)
- [ ] Can approve/reject with feedback
- [ ] Cannot skip review stages

### 4. Annotator Login
- [ ] Logout or open incognito
- [ ] Login with `annotator` / `annotator123`
- [ ] Can view annotator dashboard
- [ ] Can annotate assigned tasks
- [ ] Can submit for review
- [ ] Cannot review others' work

---

## 🔄 Workflow Test

Complete workflow test sequence:

1. **Annotator:**
   - Annotate a task
   - Submit for T1 review
   - Status: `SUBMITTED_FOR_T1_REVIEW`

2. **Team Lead:**
   - View review queue
   - Approve → Status: `SUBMITTED_FOR_T2_REVIEW`
   - Or Reject → Status: `ASSIGNED_TO_ANNOTATOR`

3. **Project Manager:**
   - View review queue
   - Approve → Status: `DELIVERED`
   - Skip T1 → Status: `DELIVERED`
   - Reject → Status: `ASSIGNED_TO_ANNOTATOR`

---

## 🐛 Troubleshooting

### Services Won't Start

```bash
# Check ports
lsof -i :8000
lsof -i :3000

# Kill processes
pkill -f "python manage.py runserver"
pkill -f "yarn start"
```

### Database Errors

```bash
# Reset database
cd label_studio
rm label_studio.sqlite3
python manage.py migrate
python manage.py createsuperuser
```

### Migration Errors

```bash
# Force fake migration
python manage.py migrate --fake-initial

# Or reset
rm label_studio.sqlite3
python manage.py migrate
```

### Import Errors

```bash
# Reinstall dependencies
cd label_studio
poetry install
cd ../web
yarn install
```

---

## 📚 Complete Documentation

### Core Guides
- **[QUICK_START.md](./QUICK_START.md)** - Get started in 5 minutes
- **[STARTUP_GUIDE.md](./STARTUP_GUIDE.md)** - Complete setup and testing
- **[IMPLEMENTATION_DEPLOYMENT_GUIDE.md](./IMPLEMENTATION_DEPLOYMENT_GUIDE.md)** - Deployment details

### Feature Summaries
- **[RBAC_IMPLEMENTATION_SUMMARY.md](./RBAC_IMPLEMENTATION_SUMMARY.md)** - RBAC system details
- **[PHASE_2_WORKFLOW_SUMMARY.md](./PHASE_2_WORKFLOW_SUMMARY.md)** - Workflow system
- **[PHASE_3_ANALYTICS_SUMMARY.md](./PHASE_3_ANALYTICS_SUMMARY.md)** - Analytics dashboards
- **[PHASE_5_LIDAR_SUMMARY.md](./PHASE_5_LIDAR_SUMMARY.md)** - LiDAR features

### References
- **[LIDAR_DEPLOYMENT_GUIDE.md](./LIDAR_DEPLOYMENT_GUIDE.md)** - LiDAR setup
- **[FINAL_IMPLEMENTATION_SUMMARY.md](./FINAL_IMPLEMENTATION_SUMMARY.md)** - Complete overview
- **[USERS_UPLOAD_TEMPLATE.csv](./USERS_UPLOAD_TEMPLATE.csv)** - CSV template

---

## 🎓 Role Permissions Summary

| Feature | Admin | Project Manager | Team Lead | Annotator |
|---------|--------|----------------|------------|------------|
| Create Projects | ✅ | ❌ | ❌ | ❌ |
| Delete Projects | ✅ | ❌ | ❌ | ❌ |
| Manage All Users | ✅ | ❌ | ❌ | ❌ |
| Add Users to Project | ✅ | ✅ | ❌ | ❌ |
| Change User Roles | ✅ | ✅ | ❌ | ❌ |
| Review Tasks (T1) | ✅ | ✅ | ✅ | ❌ |
| Review Tasks (T2) | ✅ | ✅ | ❌ | ❌ |
| Skip T1 Review | ✅ | ✅ | ❌ | ❌ |
| Annotate Tasks | ✅ | ✅ | ✅ | ✅ |
| View All Analytics | ✅ | ✅ | ❌ | ❌ |
| View Team Analytics | ✅ | ✅ | ✅ | ❌ |
| View Personal Analytics | ✅ | ✅ | ✅ | ✅ |

---

## 🔧 API Endpoints

### RBAC API
- `GET/POST /api/rbac/users/` - List/create users
- `POST /api/rbac/users/{id}/change_role/` - Change user role
- `POST /api/rbac/users/bulk_upload/` - CSV bulk upload
- `GET/POST /api/rbac/memberships/` - Project memberships
- `GET /api/rbac/free_pool/` - Free-pool users

### Workflow API
- `GET /api/workflow/tasks/my_queue/` - My task queue
- `POST /api/workflow/tasks/{id}/submit/` - Submit for review
- `POST /api/workflow/tasks/{id}/approve/` - Approve task
- `POST /api/workflow/tasks/{id}/reject/` - Reject with feedback
- `POST /api/workflow/tasks/{id}/skip_t1_review/` - Skip T1 review
- `GET /api/workflow/tasks/{id}/history/` - Task history

### Analytics API
- `GET /api/analytics/annotator/my_dashboard/` - Annotator stats
- `GET /api/analytics/team_lead/my_dashboard/` - Team Lead stats
- `GET /api/analytics/project_manager/my_dashboard/` - PM stats
- `GET /api/analytics/admin/platform_dashboard/` - Admin stats

### LiDAR API
- `POST /api/lidar/process/` - Process point cloud
- `GET /api/lidar/detect_objects/` - Detect objects
- `GET /api/lidar/object_classes/` - Get classes
- `GET /api/lidar/info/` - Point cloud info

---

## 📊 Features Implemented

### ✅ Phase 1: RBAC System
- 4-tier role hierarchy
- Role-based permissions
- User management (create, bulk upload, change role)
- Project memberships
- Free-pool management

### ✅ Phase 2: Workflow System
- 8-stage task workflow
- Task assignment queues
- Feedback system
- Task history logging
- T2 skip review capability

### ✅ Phase 3: Analytics Dashboards
- Annotator dashboard (personal stats)
- Team Lead dashboard (team performance)
- Project Manager dashboard (project metrics, cost tracking)
- Admin dashboard (platform-wide analytics)

### ✅ Phase 4: Frontend Integration
- User management components
- Dashboard components for all roles
- Task queue and review queue
- API service layer

### ✅ Phase 5: LiDAR (Core Features)
- Multi-format support (PCD, PLY, KITTI BIN, LAS/LAZ)
- Point cloud processing
- Object detection
- 3D viewer with multiple views

---

## 🎯 Next Steps

1. **Run automated setup:** `./setup_and_start.sh`
2. **Create test users:** Follow prompts in setup script
3. **Start services:** Services start automatically after setup
4. **Test each role:** Login with different users
5. **Test workflow:** Create and annotate tasks
6. **Explore dashboards:** View analytics for each role
7. **Test LiDAR:** Upload point cloud data (optional)

---

## 💡 Tips

- Use **incognito/private windows** to test different roles simultaneously
- Check logs if something goes wrong: `tail -f /tmp/label_studio_*.log`
- Use Django shell for quick user management: `python manage.py shell`
- API documentation available at: http://localhost:8000/api/schema/
- All commands are idempotent - can run multiple times

---

## 📞 Support

For issues or questions:

1. Check **[QUICK_START.md](./QUICK_START.md)** for troubleshooting
2. Review **[STARTUP_GUIDE.md](./STARTUP_GUIDE.md)** for detailed instructions
3. Check logs: `/tmp/label_studio_backend.log` and `/tmp/label_studio_frontend.log`
4. Verify database migrations: `python manage.py showmigrations`

---

## 📄 License

This implementation extends Label Studio (Apache License 2.0). All new code follows the same license.

---

**Version:** 1.0.0  
**Last Updated:** January 26, 2026  
**Status:** ✅ Production Ready

---

## 🎉 You're Ready to Go!

Run `./setup_and_start.sh` to get started, or follow the manual steps in [QUICK_START.md](./QUICK_START.md).

Happy labeling! 🚀