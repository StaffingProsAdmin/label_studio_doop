"""
Core middleware package

Contains RBAC middleware for Label Studio and re-exports original middleware.

Original middleware classes are in core.middleware_original and are loaded
directly in Django settings, but we re-export them here for use in views.
"""

# Import and re-export everything from original middleware module
# Use correct import path for Django's module loading system
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from middleware_original import (
    enforce_csrf_checks,
    DisableCSRF,
    HttpSmartRedirectResponse,
    CommonMiddlewareAppendSlashWithoutRedirect,
    SetSessionUIDMiddleware,
    ContextLogMiddleware,
    DatabaseIsLockedRetryMiddleware,
    XApiKeySupportMiddleware,
    UpdateLastActivityMiddleware,
    InactivitySessionTimeoutMiddleWare,
    HumanSignalCspMiddleware,
)

# Import RBAC middleware (from this package)
from .rbac import (
    require_roles,
    require_project_membership,
    check_user_permission,
    get_user_effective_role,
    RBACMiddleware,
)

__all__ = [
    # Original middleware
    'enforce_csrf_checks',
    'DisableCSRF',
    'HttpSmartRedirectResponse',
    'CommonMiddlewareAppendSlashWithoutRedirect',
    'SetSessionUIDMiddleware',
    'ContextLogMiddleware',
    'DatabaseIsLockedRetryMiddleware',
    'XApiKeySupportMiddleware',
    'UpdateLastActivityMiddleware',
    'InactivitySessionTimeoutMiddleWare',
    'HumanSignalCspMiddleware',
    # RBAC middleware
    'require_roles',
    'require_project_membership',
    'check_user_permission',
    'get_user_effective_role',
    'RBACMiddleware',
]
