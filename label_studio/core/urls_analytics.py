"""
Analytics URL Configuration

Routes for analytics dashboard API endpoints.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from core.api.analytics import (
    AnnotatorDashboardViewSet,
    TeamLeadDashboardViewSet,
    ProjectManagerDashboardViewSet,
    AdminDashboardViewSet,
    UserPerformanceMetricsViewSet,
    ProjectMetricsViewSet,
    SystemMetricsViewSet,
    SkillPerformanceViewSet,
    ActivityLogViewSet,
)

# Create router for ViewSets
router = DefaultRouter()

# Register Dashboard ViewSets (custom actions only)
router.register(r'annotator', AnnotatorDashboardViewSet, basename='annotator-dashboard')
router.register(r'team_lead', TeamLeadDashboardViewSet, basename='team-lead-dashboard')
router.register(r'project_manager', ProjectManagerDashboardViewSet, basename='project-manager-dashboard')
router.register(r'admin', AdminDashboardViewSet, basename='admin-dashboard')

# Register Metrics ViewSets
router.register(r'user_performance', UserPerformanceMetricsViewSet, basename='user-performance-metrics')
router.register(r'project_metrics', ProjectMetricsViewSet, basename='project-metrics')
router.register(r'system_metrics', SystemMetricsViewSet, basename='system-metrics')
router.register(r'skill_performance', SkillPerformanceViewSet, basename='skill-performance')
router.register(r'activity', ActivityLogViewSet, basename='activity-log')

# API URL patterns
_api_urlpatterns = [
    # Analytics API endpoints
    path('api/analytics/', include(router.urls)),
]

urlpatterns = _api_urlpatterns