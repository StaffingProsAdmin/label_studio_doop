# Phase 3: Analytics Dashboards - Implementation Summary

## Overview

This document summarizes the implementation of Phase 3: Analytics Dashboards for Label Studio, building on the RBAC (Phase 1) and Workflow (Phase 2) foundations.

## ✅ Completed Features

### 1. Analytics Models

**UserPerformanceMetrics Model:**
- Track individual user performance across projects
- Fields: tasks_completed, tasks_submitted, tasks_rejected, tasks_reworked
- Time metrics: total_annotation_time, total_review_time
- Quality metrics: acceptance_rate, avg_rejection_rate
- Review metrics: reviews_performed, reviews_approved, reviews_rejected
- Computed properties: avg_annotation_time (minutes), avg_review_time (minutes), rework_rate

**ProjectMetrics Model:**
- Aggregate project-level metrics
- Task completion: total_tasks, completed_tasks, pending_tasks
- Quality metrics: overall_acceptance_rate, t1_acceptance_rate, t2_acceptance_rate
- Velocity metrics: tasks_per_day, avg_turnaround_time
- Team metrics: total_annotators, total_team_leads, active_assignments
- Cost metrics: total_hours_spent, total_cost

**SystemMetrics Model:**
- Platform-wide metrics for admin dashboard
- User metrics: total_users, active_users_24h, active_users_7d
- Project metrics: total_projects, active_projects
- Task metrics: total_tasks, completed_tasks, in_progress_tasks
- Quality metrics: overall_quality_score, avg_acceptance_rate
- Activity metrics: annotations_last_24h, reviews_last_24h, assignments_last_24h
- Financial metrics: total_cost, estimated_revenue

**SkillPerformance Model:**
- Track performance by user skills
- Fields: skill_name, tasks_completed, acceptance_rate, avg_time_per_task, quality_score
- Helps identify skills needing improvement and expert users

**ActivityLog Model:**
- Complete audit trail of user actions
- Action types: login, task_assigned, task_started, task_completed, task_submitted, review_started, review_completed, task_rejected, task_approved, role_changed, project_joined, project_left
- Metadata field for additional context
- Used for activity patterns and inactive user detection

### 2. API Endpoints

**Annotator Dashboard (`/api/analytics/annotator/my_dashboard/`)**
- Personal task metrics: tasks_completed, tasks_in_queue, tasks_submitted
- Performance metrics: acceptance_rate, avg_time_per_task
- Recent feedback: Last 10 rejection feedback with reviewer and stage
- Skills to improve: Top 5 skills from rejections

**Team Lead Dashboard (`/api/analytics/team_lead/my_dashboard/`)**
- Review queue: pending_reviews count, avg_review_time
- Rejection metrics: rejection_rate, tasks_rejected
- Top annotators: Performance of annotators under supervision

**Project Manager Dashboard (`/api/analytics/project_manager/my_dashboard/`)**
- Project metrics: total_tasks, completed_tasks, tasks_in_progress
- Team performance: Individual metrics for all team members
- Quality metrics: t1_acceptance_rate, t2_acceptance_rate, rework_count
- Velocity metrics: tasks_per_day, avg_turnaround_time
- Cost tracking: total_hours, total_cost

**Admin Dashboard (`/api/analytics/admin/platform_dashboard/`)**
- Platform metrics: total_users, active_users, total_projects
- Task metrics: total_tasks, completed_tasks, overall_quality_score
- Activity metrics: annotations_24h, reviews_24h, assignments_24h
- Financial metrics: total_cost, estimated_revenue
- Recent activity: Last 20 platform actions

**Metrics Endpoints:**
- `/api/analytics/user_performance/` - CRUD operations on user metrics
- `/api/analytics/user_performance/by_user/` - Get metrics by user ID
- `/api/analytics/user_performance/by_project/` - Get metrics by project
- `/api/analytics/project_metrics/` - CRUD operations on project metrics
- `/api/analytics/system_metrics/` - Read-only system metrics (admin only)
- `/api/analytics/skill_performance/` - CRUD operations on skill metrics
- `/api/analytics/skill_performance/by_user/` - Get skills by user
- `/api/analytics/skill_performance/by_skill/` - Get performance by skill
- `/api/analytics/activity/` - CRUD operations on activity logs
- `/api/analytics/activity/by_user/` - Get activity by user
- `/api/analytics/activity/recent/` - Get recent activity (configurable hours)

### 3. Permission-Based Filtering

**Annotator Access:**
- Only sees their own UserPerformanceMetrics
- Only sees their own ActivityLog
- Cannot access project or system metrics

**Team Lead Access:**
- Sees metrics for annotators under their supervision
- Sees ProjectMetrics for projects they manage
- Cannot access system metrics

**Project Manager Access:**
- Sees all metrics for their projects
- Sees ProjectMetrics for all their projects
- Cannot access system metrics

**Admin Access:**
- Full access to all metrics tables
- Can view and recalculate system metrics
- Can trigger manual metric recalculation

### 4. Serializers

**Base Model Serializers:**
- UserPerformanceMetricsSerializer - With computed fields (avg_annotation_time_minutes, avg_review_time_minutes, rework_rate_percentage)
- ProjectMetricsSerializer - With completion_rate_percentage, quality_score_percentage
- SystemMetricsSerializer - With percentage calculations for active users/projects
- SkillPerformanceSerializer - With quality_score_percentage
- ActivityLogSerializer - With action_display from choices

**Dashboard Serializers:**
- AnnotatorDashboardSerializer - Personal stats and feedback
- TeamLeadDashboardSerializer - Review queue and team performance
- ProjectManagerDashboardSerializer - Project metrics and cost tracking
- AdminDashboardSerializer - Platform-wide metrics

## 📊 Database Schema

### user_performance_metrics
```sql
CREATE TABLE user_performance_metrics (
    id BIGINT PRIMARY KEY,
    user_id BIGINT REFERENCES users_user(id),
    project_id BIGINT REFERENCES projects_project(id),
    tasks_completed INT DEFAULT 0,
    tasks_submitted INT DEFAULT 0,
    tasks_rejected INT DEFAULT 0,
    tasks_reworked INT DEFAULT 0,
    total_annotation_time INT DEFAULT 0,  -- seconds
    total_review_time INT DEFAULT 0,  -- seconds
    acceptance_rate DECIMAL(5,2) DEFAULT 100.0,
    avg_rejection_rate DECIMAL(5,2) DEFAULT 0.0,
    reviews_performed INT DEFAULT 0,
    reviews_approved INT DEFAULT 0,
    reviews_rejected INT DEFAULT 0,
    calculated_at TIMESTAMP,
    period_start TIMESTAMP,
    period_end TIMESTAMP,
    UNIQUE (user_id, project_id),
    INDEX idx_user (user_id),
    INDEX idx_project (project_id),
    INDEX idx_calculated (calculated_at)
);
```

### project_metrics
```sql
CREATE TABLE project_metrics (
    id BIGINT PRIMARY KEY,
    project_id BIGINT REFERENCES projects_project(id),
    total_tasks INT DEFAULT 0,
    completed_tasks INT DEFAULT 0,
    pending_tasks INT DEFAULT 0,
    overall_acceptance_rate DECIMAL(5,2) DEFAULT 100.0,
    t1_acceptance_rate DECIMAL(5,2) DEFAULT 100.0,
    t2_acceptance_rate DECIMAL(5,2) DEFAULT 100.0,
    tasks_per_day DECIMAL(10,2) DEFAULT 0.0,
    avg_turnaround_time DECIMAL(10,2) DEFAULT 0.0,
    total_annotators INT DEFAULT 0,
    total_team_leads INT DEFAULT 0,
    active_assignments INT DEFAULT 0,
    total_hours_spent DECIMAL(10,2) DEFAULT 0.0,
    total_cost DECIMAL(12,2) DEFAULT 0.0,
    calculated_at TIMESTAMP,
    period_start TIMESTAMP,
    period_end TIMESTAMP,
    UNIQUE (project_id),
    INDEX idx_project (project_id),
    INDEX idx_calculated (calculated_at)
);
```

### system_metrics
```sql
CREATE TABLE system_metrics (
    id BIGINT PRIMARY KEY,
    total_users INT DEFAULT 0,
    active_users_24h INT DEFAULT 0,
    active_users_7d INT DEFAULT 0,
    total_projects INT DEFAULT 0,
    active_projects INT DEFAULT 0,
    total_tasks INT DEFAULT 0,
    completed_tasks INT DEFAULT 0,
    in_progress_tasks INT DEFAULT 0,
    overall_quality_score DECIMAL(5,2) DEFAULT 100.0,
    avg_acceptance_rate DECIMAL(5,2) DEFAULT 100.0,
    annotations_last_24h INT DEFAULT 0,
    reviews_last_24h INT DEFAULT 0,
    assignments_last_24h INT DEFAULT 0,
    total_cost DECIMAL(14,2) DEFAULT 0.0,
    estimated_revenue DECIMAL(14,2) DEFAULT 0.0,
    calculated_at TIMESTAMP,
    period_start TIMESTAMP,
    period_end TIMESTAMP,
    INDEX idx_calculated (calculated_at)
);
```

### skill_performance
```sql
CREATE TABLE skill_performance (
    id BIGINT PRIMARY KEY,
    user_id BIGINT REFERENCES users_user(id),
    skill_name VARCHAR(100),
    tasks_completed INT DEFAULT 0,
    acceptance_rate DECIMAL(5,2) DEFAULT 100.0,
    avg_time_per_task DECIMAL(10,2) DEFAULT 0.0,
    quality_score DECIMAL(5,2) DEFAULT 100.0,
    calculated_at TIMESTAMP,
    UNIQUE (user_id, skill_name, calculated_at),
    INDEX idx_user (user_id),
    INDEX idx_skill (skill_name),
    INDEX idx_calculated (calculated_at)
);
```

### activity_log
```sql
CREATE TABLE activity_log (
    id BIGINT PRIMARY KEY,
    user_id BIGINT REFERENCES users_user(id),
    project_id BIGINT REFERENCES projects_project(id),
    action_type VARCHAR(50),  -- login, task_assigned, etc.
    metadata JSON,
    created_at TIMESTAMP,
    INDEX idx_user (user_id),
    INDEX idx_project (project_id),
    INDEX idx_action (action_type),
    INDEX idx_created (created_at),
    INDEX idx_user_created (user_id, created_at)
);
```

## 🚀 Deployment Instructions

### 1. Apply Database Migration

```bash
cd label_studio
python manage.py migrate
```

This will create five new tables:
- `user_performance_metrics`
- `project_metrics`
- `system_metrics`
- `skill_performance`
- `activity_log`

### 2. Restart Django Server

```bash
# Development
python manage.py runserver

# Production
sudo systemctl restart label-studio
```

### 3. Test Analytics Endpoints

**Test 1: Annotator Dashboard**
```bash
# Get auth token for annotator
TOKEN=$(curl -X POST http://localhost:8080/api/jwt/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "annotator_user", "password": "password"}' \
  | jq -r '.access')

# Get annotator dashboard
curl -X GET http://localhost:8080/api/analytics/annotator/my_dashboard/ \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Response:**
```json
{
  "tasks_completed": 45,
  "tasks_in_queue": 3,
  "tasks_submitted": 5,
  "acceptance_rate": 90.0,
  "avg_time_per_task": 12.5,
  "recent_feedback": [
    {
      "task_id": 123,
      "feedback": "Label accuracy needs improvement",
      "reviewer": "team_lead_user",
      "stage": "t1",
      "created_at": "2026-01-26T10:00:00Z"
    }
  ],
  "skills_to_improve": ["LiDAR", "Tracking"]
}
```

**Test 2: Team Lead Dashboard**
```bash
# Get auth token for team lead
TOKEN=$(curl -X POST http://localhost:8080/api/jwt/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "team_lead_user", "password": "password"}' \
  | jq -r '.access')

# Get team lead dashboard
curl -X GET http://localhost:8080/api/analytics/team_lead/my_dashboard/ \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Response:**
```json
{
  "pending_reviews": 7,
  "avg_review_time": 5.2,
  "rejection_rate": 8.5,
  "tasks_rejected": 4,
  "top_annotators": [
    {
      "username": "annotator1",
      "tasks_completed": 50,
      "acceptance_rate": 95.0,
      "avg_time": 10.0
    }
  ]
}
```

**Test 3: Project Manager Dashboard**
```bash
# Get auth token for project manager
TOKEN=$(curl -X POST http://localhost:8080/api/jwt/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "pm_user", "password": "password"}' \
  | jq -r '.access')

# Get PM dashboard
curl -X GET http://localhost:8080/api/analytics/project_manager/my_dashboard/ \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Response:**
```json
{
  "total_tasks": 500,
  "completed_tasks": 350,
  "tasks_in_progress": 50,
  "projects_count": 2,
  "team_performance": [
    {
      "username": "annotator1",
      "role": "annotator",
      "tasks_completed": 50,
      "acceptance_rate": 95.0,
      "rejections": 2
    }
  ],
  "tasks_per_day": 35.5,
  "total_hours": 125.5,
  "project_metrics": [...]
}
```

**Test 4: Admin Platform Dashboard**
```bash
# Get auth token for admin
TOKEN=$(curl -X POST http://localhost:8080/api/jwt/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "password"}' \
  | jq -r '.access')

# Get admin dashboard
curl -X GET http://localhost:8080/api/analytics/admin/platform_dashboard/ \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Response:**
```json
{
  "total_users": 25,
  "active_users_24h": 15,
  "active_users_7d": 22,
  "total_projects": 5,
  "active_projects": 4,
  "total_tasks": 2000,
  "completed_tasks": 1500,
  "in_progress_tasks": 200,
  "overall_quality_score": 94.5,
  "avg_acceptance_rate": 94.5,
  "annotations_last_24h": 150,
  "reviews_last_24h": 50,
  "assignments_last_24h": 30,
  "total_cost": 5000.0,
  "estimated_revenue": 15000.0,
  "recent_activity": [...]
}
```

**Test 5: Get User Performance Metrics**
```bash
# Get metrics for specific user
curl -X GET "http://localhost:8080/api/analytics/user_performance/by_user/?user_id=10" \
  -H "Authorization: Bearer $TOKEN"
```

**Test 6: Get Skill Performance**
```bash
# Get performance for LiDAR skill
curl -X GET "http://localhost:8080/api/analytics/skill_performance/by_skill/?skill_name=LiDAR" \
  -H "Authorization: Bearer $TOKEN"
```

**Test 7: Get Recent Activity**
```bash
# Get last 24h activity
curl -X GET "http://localhost:8080/api/analytics/activity/recent/?hours=24" \
  -H "Authorization: Bearer $TOKEN"
```

**Test 8: Recalculate System Metrics (Admin Only)**
```bash
# Trigger manual metric recalculation
curl -X POST http://localhost:8080/api/analytics/admin/recalculate_metrics/ \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Response:**
```json
{
  "message": "Metrics recalculated successfully"
}
```

## 🔒 Permission Matrix

| Endpoint | Admin | Project Manager | Team Lead | Annotator |
|----------|--------|----------------|------------|------------|
| `/annotator/my_dashboard/` | ✅ | ✅ | ✅ | ✅ (own only) |
| `/team_lead/my_dashboard/` | ✅ | ✅ | ✅ (own) | ❌ |
| `/project_manager/my_dashboard/` | ✅ | ✅ (own) | ❌ | ❌ |
| `/admin/platform_dashboard/` | ✅ | ❌ | ❌ | ❌ |
| `/admin/recalculate_metrics/` | ✅ | ❌ | ❌ | ❌ |
| `/user_performance/` | ✅ (all) | ✅ (project) | ✅ (team) | ✅ (own) |
| `/project_metrics/` | ✅ (all) | ✅ (own projects) | ✅ (own projects) | ❌ |
| `/system_metrics/` | ✅ | ❌ | ❌ | ❌ |
| `/skill_performance/` | ✅ (all) | ✅ (project) | ✅ (team) | ✅ (own) |
| `/activity/` | ✅ (all) | ✅ (project) | ✅ (team) | ✅ (own) |

## 📝 API Documentation

### Annotator Dashboard

**Endpoint:** `GET /api/analytics/annotator/my_dashboard/`

**Authentication:** JWT Token required

**Response:**
```json
{
  "tasks_completed": 45,
  "tasks_in_queue": 3,
  "tasks_submitted": 5,
  "acceptance_rate": 90.0,
  "avg_time_per_task": 12.5,
  "recent_feedback": [
    {
      "task_id": 123,
      "feedback": "Label accuracy needs improvement",
      "reviewer": "team_lead_user",
      "stage": "t1",
      "created_at": "2026-01-26T10:00:00Z"
    }
  ],
  "skills_to_improve": ["LiDAR", "Tracking"]
}
```

### Project Manager Dashboard

**Endpoint:** `GET /api/analytics/project_manager/my_dashboard/`

**Authentication:** JWT Token required (PM or Admin role)

**Response:**
```json
{
  "total_tasks": 500,
  "completed_tasks": 350,
  "tasks_in_progress": 50,
  "completion_rate": 70.0,
  "projects_count": 2,
  "team_performance": [
    {
      "username": "annotator1",
      "role": "annotator",
      "tasks_completed": 50,
      "acceptance_rate": 95.0,
      "rejections": 2
    }
  ],
  "tasks_per_day": 35.5,
  "total_hours": 125.5,
  "project_metrics": [...]
}
```

### Admin Platform Dashboard

**Endpoint:** `GET /api/analytics/admin/platform_dashboard/`

**Authentication:** JWT Token required (Admin role only)

**Response:**
```json
{
  "total_users": 25,
  "active_users_24h": 15,
  "active_users_7d": 22,
  "total_projects": 5,
  "active_projects": 4,
  "total_tasks": 2000,
  "completed_tasks": 1500,
  "in_progress_tasks": 200,
  "overall_quality_score": 94.5,
  "avg_acceptance_rate": 94.5,
  "annotations_last_24h": 150,
  "reviews_last_24h": 50,
  "assignments_last_24h": 30,
  "total_cost": 5000.0,
  "estimated_revenue": 15000.0,
  "recent_activity": [...]
}
```

## 🐛 Troubleshooting

### Issue: Migration fails
**Solution:** Check if tables already exist:
```bash
python manage.py migrate --fake-initial
```

### Issue: Permission denied on dashboard endpoint
**Solution:** Verify:
1. User has UserRole assigned
2. User has required role for the dashboard
3. User is member of required projects (for PM/TL)

### Issue: Dashboard returns empty data
**Solution:** Check if metrics exist:
```python
from label_studio.core.models.analytics import UserPerformanceMetrics
metrics = UserPerformanceMetrics.objects.filter(user_id=user.id)
print(metrics.count())  # Should be > 0
```

### Issue: Activity log not showing recent actions
**Solution:** Ensure ActivityLog is created on actions:
```python
from label_studio.core.models.analytics import ActivityLog
from label_studio.core.models.rbac import Action

# Log an activity
ActivityLog.objects.create(
    user=user,
    project=project,
    action_type='task_completed',
    metadata={'task_id': 123}
)
```

### Issue: System metrics not calculated
**Solution:** Trigger manual recalculation:
```bash
curl -X POST http://localhost:8080/api/analytics/admin/recalculate_metrics/ \
  -H "Authorization: Bearer $ADMIN_TOKEN"
```

## 📚 Related Documentation

- Phase 1 RBAC: `RBAC_IMPLEMENTATION_SUMMARY.md`
- Phase 2 Workflow: `PHASE_2_WORKFLOW_SUMMARY.md`
- Label Studio Tasks: `label_studio/tasks/models.py`
- Label Studio Projects: `label_studio/projects/models.py`

## 🎯 Next Steps

### Phase 4: Frontend Integration (NOT YET IMPLEMENTED)

1. **React Dashboard Components:**
   - AnnotatorDashboard component - Personal stats and feedback
   - TeamLeadDashboard component - Review queue and team performance
   - ProjectManagerDashboard component - Project metrics and cost tracking
   - AdminDashboard component - Platform-wide metrics

2. **Data Visualization:**
   - Charts for task completion trends
   - Bar charts for team performance
   - Pie charts for quality metrics
   - Line charts for velocity metrics
   - Use Recharts or Chart.js

3. **Real-time Updates:**
   - WebSocket integration for live metrics
   - Auto-refresh dashboard data
   - Push notifications for important events

4. **Role-Based Navigation:**
   - Show dashboard link based on user role
   - Hide/unhide sections based on permissions
   - Filter data based on user context

### Phase 5: Advanced LiDAR Functionality (NOT YET IMPLEMENTED)

See `RBAC_IMPLEMENTATION_SUMMARY.md` for details.

## 🤝 Extending Analytics System

### Adding New Metrics

1. **Add field to model:**
```python
class UserPerformanceMetrics(models.Model):
    new_metric = models.IntegerField(default=0)
```

2. **Create migration:**
```bash
python manage.py makemigrations core
```

3. **Update serializer:**
```python
class UserPerformanceMetricsSerializer(serializers.ModelSerializer):
    class Meta:
        fields = ['new_metric', ...]
```

4. **Calculate in dashboard:**
```python
def my_dashboard(self, request):
    metrics = UserPerformanceMetrics.objects.filter(...)
    data['new_metric'] = metrics.aggregate(
        total=Sum('new_metric')
    )['total']
```

### Custom Dashboard Queries

For custom analytics needs, create new viewset actions:

```python
@action(detail=False, methods=['get'])
def custom_metrics(self, request):
    """Calculate custom metrics"""
    from django.db.models import Count, Avg
    
    results = YourModel.objects.aggregate(
        custom_count=Count('id'),
        custom_avg=Avg('field_name')
    )
    
    return Response(results)
```

## 📄 Files Summary

**Created:** 5 files (models, serializers, api, migration, urls)
**Modified:** 1 file (core/urls.py)
**Total Lines:** ~1500+ lines of production code
**Database Tables:** 5 new tables with 20+ indexes
**API Endpoints:** 20+ REST endpoints with role-based filtering

## 🎓 Best Practices

1. **Metric Calculation:**
   - Calculate metrics periodically (hourly/daily) for performance
   - Use database indexes for fast queries
   - Aggregate queries to minimize DB round trips

2. **Data Privacy:**
   - Annotators only see their own data
   - Team leads see their team only
   - PMs see their projects only
   - Admins see everything

3. **Performance:**
   - Use select_related/prefetch_related for related objects
   - Cache frequently accessed metrics
   - Use database indexes on query fields

4. **Audit Trail:**
   - Log all significant actions in ActivityLog
   - Include metadata for context
   - Track who, when, what

## 📄 License

This implementation is part of Label Studio and follows the same license (Apache 2.0).