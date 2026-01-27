"""
Workflow URL Configuration

Routes for workflow and task routing API endpoints.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from core.api.workflow import (
    TaskWorkflowViewSet,
    TaskReviewViewSet,
    WorkflowHistoryViewSet,
    TaskAssignmentViewSet,
)

# Create router for ViewSets
router = DefaultRouter()

# Register ViewSets
router.register(r'tasks/workflow', TaskWorkflowViewSet, basename='task-workflow')
router.register(r'tasks/reviews', TaskReviewViewSet, basename='task-reviews')
router.register(r'tasks/workflow_history', WorkflowHistoryViewSet, basename='workflow-history')
router.register(r'tasks/assignments', TaskAssignmentViewSet, basename='task-assignments')

# API URL patterns
_api_urlpatterns = [
    # Workflow API endpoints
    path('api/workflow/', include(router.urls)),
]

urlpatterns = _api_urlpatterns