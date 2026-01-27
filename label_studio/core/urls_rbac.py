"""
RBAC URL Configuration

Routes for Role-Based Access Control API endpoints.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from core.api.rbac import UserRoleViewSet, ProjectMembershipViewSet, FreePoolViewSet

# Create router for ViewSets
router = DefaultRouter()

# Register ViewSets
router.register(r'users/roles', UserRoleViewSet, basename='user-roles')
router.register(r'projects/memberships', ProjectMembershipViewSet, basename='project-memberships')
router.register(r'users/free_pool', FreePoolViewSet, basename='free-pool')

# API URL patterns
_api_urlpatterns = [
    # RBAC API endpoints
    path('api/rbac/', include(router.urls)),
]

urlpatterns = _api_urlpatterns