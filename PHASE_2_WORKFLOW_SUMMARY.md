# Phase 2: Workflow & Task Routing - Implementation Summary

## Overview

This document summarizes the implementation of Phase 2: Workflow & Task Routing system for Label Studio, building on the RBAC foundation from Phase 1.

## ✅ Completed Features

### 1. Workflow State Machine

**Implemented Workflow States:**
- `ASSIGNED_TO_ANNOTATOR` - Task assigned to annotator
- `SUBMITTED_FOR_T1_REVIEW` - Task submitted for Team Lead review
- `T1_APPROVED` - Task approved by Team Lead
- `T1_REJECTED` - Task rejected by Team Lead (returns to annotator)
- `SUBMITTED_FOR_T2_REVIEW` - Task submitted for Project Manager review
- `T2_APPROVED` - Task approved by Project Manager (completed)
- `T2_REJECTED` - Task rejected by Project Manager (returns to annotator)
- `T2_SKIPPED_REVIEW` - Project Manager skipped T1 review

**State Transition Flow:**
```
ASSIGNED_TO_ANNOTATOR
    ↓ (annotator submits)
SUBMITTED_FOR_T1_REVIEW
    ↓ (T1 approves)
T1_APPROVED
    ↓
SUBMITTED_FOR_T2_REVIEW
    ↓ (T2 approves)
T2_APPROVED ✅ (COMPLETED)
    
Alternative paths:
SUBMITTED_FOR_T1_REVIEW → T1_REJECTED → ASSIGNED_TO_ANNOTATOR (with feedback)
SUBMITTED_FOR_T2_REVIEW → T2_REJECTED → ASSIGNED_TO_ANNOTATOR (with feedback)
SUBMITTED_FOR_T1_REVIEW → T2_SKIPPED_REVIEW → SUBMITTED_FOR_T2_REVIEW
```

### 2. Database Models

**TaskReview Model:**
- Tracks all task reviews performed by reviewers
- Fields: task, reviewer, annotation, action, review_stage, feedback, feedback_data
- Methods: Automatic display of action/stage choices
- Indexes: task, reviewer, review_stage, action, created_at

**WorkflowHistory Model:**
- Complete audit trail of all state transitions
- Fields: task, changed_by, annotation, from_stage, to_stage, transition_type, metadata
- Metadata includes: assignment IDs, feedback, reassignment details
- Indexes: task, changed_by, to_stage, created_at

**TaskAssignment Model:**
- Manages task assignments and queues
- Fields: task, assigned_to, assigned_by, project, assigned_role, status, priority, due_date
- Status choices: pending, in_progress, completed, reassigned
- Methods: `mark_complete()`, `mark_reassigned()`, `mark_in_progress()`
- Indexes: task, assigned_to, project, status, priority (compound)

### 3. API Endpoints

**Task Workflow Transitions (`/api/workflow/tasks/workflow/{id}/transition/`)**
- `POST /{id}/transition/` - Perform workflow action
  - Actions: submit, approve, reject, skip_review, reassign
  - Role-based permission checks
  - Automatic workflow history logging

**Task Reviews (`/api/workflow/tasks/reviews/`)**
- `GET /` - List all reviews (filterable)
- `POST /` - Create new review
- `GET /my_reviews/` - Get reviews by current user
- `GET /by_task/?task_id=X` - Get reviews for specific task

**Workflow History (`/api/workflow/tasks/workflow_history/`)**
- `GET /` - List all history (filterable)
- `GET /by_task/?task_id=X` - Get workflow history for task

**Task Assignments (`/api/workflow/tasks/assignments/`)**
- `GET /` - List all assignments (filterable)
- `POST /` - Create assignment
- `PUT /{id}/` - Update assignment
- `DELETE /{id}/` - Delete assignment
- `GET /my_queue/` - Get current user's task queue
- `GET /by_project/?project_id=X` - Get project assignments
- `POST /bulk_assign/` - Bulk assign tasks (max 100)
- `POST /{id}/mark_complete/` - Mark assignment complete
- `POST /{id}/mark_in_progress/` - Mark assignment in progress

### 4. Serializers

**TaskReviewSerializer:**
- Full serialization with display fields
- Validates action/stage combinations
- Prevents skipping T1 reviews

**WorkflowHistorySerializer:**
- Read-only serialization for audit trail
- Includes changed_by username

**TaskAssignmentSerializer:**
- Full serialization with status display
- Prevents duplicate assignments
- Supports bulk operations

**TaskWorkflowTransitionSerializer:**
- Validates transition requests
- Requires feedback for rejections
- Requires reassign_to for reassignments
- Requires review_stage for approve/reject/skip

### 5. Business Logic

**Permission Enforcement:**
- Submit: Only annotators can submit tasks
- Approve T1: Team Lead, PM, or Admin
- Approve T2: Project Manager or Admin
- Reject T1/T2: Appropriate reviewer role
- Skip Review: Only Project Manager or Admin
- Reassign: Only Project Manager or Admin

**Automatic Reassignment on Rejection:**
- When a task is rejected, it's automatically reassigned to the original annotator
- Priority is increased by 10 for rework tasks
- Feedback is attached to the new assignment

**Workflow History Tracking:**
- Every state transition is logged
- Includes metadata: reviewer IDs, feedback content, assignment IDs
- Provides complete audit trail

## 📊 Database Schema

### task_review
```sql
CREATE TABLE task_review (
    id BIGINT PRIMARY KEY,
    task_id BIGINT REFERENCES tasks_task(id),
    reviewer_id BIGINT REFERENCES users_user(id),
    annotation_id BIGINT REFERENCES tasks_annotation(id),
    action VARCHAR(20), -- approved, rejected, skipped
    review_stage VARCHAR(20), -- t1, t2
    feedback TEXT,
    feedback_data JSON,
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    INDEX idx_task (task_id),
    INDEX idx_reviewer (reviewer_id),
    INDEX idx_review_stage (review_stage),
    INDEX idx_action (action),
    INDEX idx_created (created_at)
);
```

### workflow_history
```sql
CREATE TABLE workflow_history (
    id BIGINT PRIMARY KEY,
    task_id BIGINT REFERENCES tasks_task(id),
    changed_by_id BIGINT REFERENCES users_user(id),
    annotation_id BIGINT REFERENCES tasks_annotation(id),
    from_stage VARCHAR(50),
    to_stage VARCHAR(50),
    transition_type VARCHAR(50),
    metadata JSON,
    created_at TIMESTAMP,
    INDEX idx_task (task_id),
    INDEX idx_changed_by (changed_by_id),
    INDEX idx_to_stage (to_stage),
    INDEX idx_created (created_at)
);
```

### task_assignment
```sql
CREATE TABLE task_assignment (
    id BIGINT PRIMARY KEY,
    task_id BIGINT REFERENCES tasks_task(id),
    assigned_to_id BIGINT REFERENCES users_user(id),
    assigned_by_id BIGINT REFERENCES users_user(id),
    project_id BIGINT REFERENCES projects_project(id),
    assigned_role VARCHAR(20), -- admin, project_manager, team_lead, annotator
    status VARCHAR(20), -- pending, in_progress, completed, reassigned
    priority INT DEFAULT 0,
    due_date TIMESTAMP,
    assigned_at TIMESTAMP,
    completed_at TIMESTAMP,
    reassigned_at TIMESTAMP,
    INDEX idx_task (task_id),
    INDEX idx_assigned_to (assigned_to_id),
    INDEX idx_project (project_id),
    INDEX idx_status (status),
    INDEX idx_priority (priority, assigned_at),
    INDEX idx_queue (assigned_to, status, priority)
);
```

## 🚀 Deployment Instructions

### 1. Apply Database Migration

```bash
cd label_studio
python manage.py migrate core 0005
```

This will create three new tables:
- `task_review`
- `workflow_history`
- `task_assignment`

### 2. Restart Django Server

```bash
# Development
python manage.py runserver

# Production
sudo systemctl restart label-studio
```

### 3. Test Workflow Transitions

**Test 1: Submit Task for Review**
```bash
# Get auth token
TOKEN=$(curl -X POST http://localhost:8080/api/jwt/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "annotator_user", "password": "password"}' \
  | jq -r '.access')

# Submit task
curl -X POST http://localhost:8080/api/workflow/tasks/workflow/1/transition/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "action": "submit"
  }'
```

**Test 2: Approve Task (T1 Review)**
```bash
# T1 reviewer token
TOKEN=$(curl -X POST http://localhost:8080/api/jwt/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "team_lead_user", "password": "password"}' \
  | jq -r '.access')

# Approve task
curl -X POST http://localhost:8080/api/workflow/tasks/workflow/1/transition/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "action": "approve",
    "review_stage": "t1"
  }'
```

**Test 3: Reject Task with Feedback**
```bash
# Reject task
curl -X POST http://localhost:8080/api/workflow/tasks/workflow/1/transition/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "action": "reject",
    "review_stage": "t2",
    "feedback": "Label quality needs improvement. Please review bounding box accuracy.",
    "feedback_data": {
      "issues": ["bounding_box_accuracy", "label_consistency"],
      "severity": "medium"
    }
  }'
```

**Test 4: Skip T1 Review**
```bash
# PM can skip T1 review
curl -X POST http://localhost:8080/api/workflow/tasks/workflow/1/transition/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "action": "skip_review"
  }'
```

**Test 5: Reassign Task**
```bash
# Reassign to different user
curl -X POST http://localhost:8080/api/workflow/tasks/workflow/1/transition/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "action": "reassign",
    "reassign_to": 15
  }'
```

**Test 6: Bulk Assign Tasks**
```bash
# Bulk assign multiple tasks
curl -X POST http://localhost:8080/api/workflow/tasks/assignments/bulk_assign/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "task_ids": [1, 2, 3, 4, 5],
    "assigned_to": 10,
    "priority": 1,
    "due_date": "2026-02-01T00:00:00Z"
  }'
```

**Test 7: Get User's Task Queue**
```bash
# Get my queue
curl -X GET http://localhost:8080/api/workflow/tasks/assignments/my_queue/ \
  -H "Authorization: Bearer $TOKEN"
```

**Test 8: Get Task Workflow History**
```bash
# Get workflow history for task
curl -X GET "http://localhost:8080/api/workflow/tasks/workflow_history/by_task/?task_id=1" \
  -H "Authorization: Bearer $TOKEN"
```

## 🔒 Permission Matrix

| Action | Admin | Project Manager | Team Lead | Annotator |
|---------|--------|----------------|------------|------------|
| Submit task | ✅ | ✅ | ✅ | ✅ |
| Approve T1 | ✅ | ✅ | ✅ | ❌ |
| Approve T2 | ✅ | ✅ | ❌ | ❌ |
| Reject T1 | ✅ | ✅ | ✅ | ❌ |
| Reject T2 | ✅ | ✅ | ❌ | ❌ |
| Skip T1 review | ✅ | ✅ | ❌ | ❌ |
| Reassign task | ✅ | ✅ | ❌ | ❌ |
| View reviews | ✅ | ✅ | ✅ | ✅ |
| View workflow history | ✅ | ✅ | ✅ | ✅ |
| View task queues | ✅ | ✅ | ✅ | ✅ |
| Bulk assign tasks | ✅ | ✅ | ❌ | ❌ |

## 📝 API Documentation

### Workflow Transition Endpoint

**Endpoint:** `POST /api/workflow/tasks/workflow/{id}/transition/`

**Request Body:**
```json
{
  "action": "submit|approve|reject|skip_review|reassign",
  "review_stage": "t1|t2",  // Required for approve/reject/skip
  "feedback": "Task needs improvement",  // Required for reject
  "feedback_data": {
    "issues": ["accuracy", "consistency"],
    "severity": "medium"
  },
  "reassign_to": 15  // Required for reassign
}
```

**Response:**
```json
{
  "message": "Task approved at T1 review",
  "new_state": "t1_approved"
}
```

### Bulk Assignment Endpoint

**Endpoint:** `POST /api/workflow/tasks/assignments/bulk_assign/`

**Request Body:**
```json
{
  "task_ids": [1, 2, 3, 4, 5],
  "assigned_to": 10,
  "priority": 1,
  "due_date": "2026-02-01T00:00:00Z"
}
```

**Response:**
```json
{
  "message": "Created 5 assignments",
  "assignment_ids": [101, 102, 103, 104, 105]
}
```

### Task Queue Response

**Endpoint:** `GET /api/workflow/tasks/assignments/my_queue/`

**Response:**
```json
{
  "count": 3,
  "next": null,
  "previous": null,
  "results": [
    {
      "task_id": 1,
      "task_data": {
        "image": "https://example.com/image1.jpg",
        "label": "car"
      },
      "assignment_id": 101,
      "status": "pending",
      "priority": 5,
      "assigned_at": "2026-01-26T10:00:00Z",
      "due_date": "2026-01-27T10:00:00Z"
    }
  ]
}
```

## 🐛 Troubleshooting

### Issue: Migration fails
**Solution:** Check if tables already exist:
```bash
python manage.py migrate --fake-initial
```

### Issue: Permission denied on workflow action
**Solution:** Verify:
1. User has UserRole assigned
2. User has required role for the action
3. Task is assigned to user (for submit action)

### Issue: Task not assigned to user
**Solution:** Check TaskAssignment:
```python
from label_studio.core.models.workflow import TaskAssignment
assignments = TaskAssignment.objects.filter(
    task_id=1,
    assigned_to=user,
    status='pending'
)
```

### Issue: Workflow history not showing
**Solution:** Ensure WorkflowHistory model is imported and queries are correct:
```python
from label_studio.core.models.workflow import WorkflowHistory
history = WorkflowHistory.objects.filter(task_id=1).order_by('-created_at')
```

## 📚 Related Documentation

- Phase 1 RBAC: `RBAC_IMPLEMENTATION_SUMMARY.md`
- Label Studio Tasks: `label_studio/tasks/models.py`
- Label Studio Projects: `label_studio/projects/models.py`

## 🎯 Next Steps

### Phase 3: Analytics Dashboards (NOT YET IMPLEMENTED)

1. **Admin Dashboard:**
   - Platform-wide metrics
   - User activity across all projects
   - Project health scores
   - Revenue metrics

2. **Project Manager Dashboard:**
   - Project-specific metrics
   - Team performance per annotator/team lead
   - Quality metrics (rejection rate, rework count)
   - Velocity metrics (tasks/day)
   - Cost tracking

3. **Team Lead Dashboard:**
   - Annotator performance
   - Pending review queue
   - Average review time
   - Rejection rate issued

4. **Annotator Dashboard:**
   - Personal stats only
   - Feedback received
   - Skill improvement suggestions

### Phase 4: Frontend Integration (NOT YET IMPLEMENTED)

1. **React Components:**
   - Workflow transition interface
   - Task queue view
   - Review interface with feedback
   - Bulk assignment UI
   - Workflow history viewer

2. **Navigation:**
   - Role-based menu items
   - Dashboard links
   - Queue badges

### Phase 5: Advanced LiDAR Functionality (NOT YET IMPLEMENTED)

See `RBAC_IMPLEMENTATION_SUMMARY.md` for details.

## 🤝 Contributing

When extending the workflow system:

1. **Add new states:** Update `TaskWorkflowState` enum
2. **Add new transitions:** Add action to `TaskWorkflowTransitionSerializer`
3. **Update permissions:** Add role checks in workflow methods
4. **Create migrations:** Always use `python manage.py makemigrations`
5. **Test transitions:** Write unit tests for state transitions
6. **Document changes:** Update this summary and API docs

## 📄 License

This implementation is part of Label Studio and follows the same license (Apache 2.0).