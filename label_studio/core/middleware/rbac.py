"""
RBAC Middleware for enforcing role-based access control

This middleware enforces role-based permissions for API endpoints
and provides helper functions for checking user permissions.
"""

from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.utils.deprecation import MiddlewareMixin


class RBACMiddleware(MiddlewareMixin):
    """
    Middleware to enforce RBAC permissions on API requests.
    
    This middleware checks if the user has the required role/permissions
    before allowing access to protected endpoints.
    """
    
    # Public endpoints that don't require authentication
    PUBLIC_ENDPOINTS = [
        '/api/',
        '/api/auth',
        '/api/health',
        '/api/docs',
        '/api/django',  # Django auth endpoints
    ]
    
    # Endpoints that should bypass RBAC checks
    BYPASS_RBAC_ENDPOINTS = [
        '/user/login/',
        '/user/signup/',
        '/api/django/users/login/',
        '/api/django/users/signup/',
    ]
    
    def process_view(self, request, view_func, view_args, view_kwargs):
        """
        Check permissions before view is executed.
        
        This method checks if:
        1. User is authenticated (for non-public endpoints)
        2. User has required role for endpoint
        3. User has project access (if project_id in request)
        """
        path = request.path
        
        # Skip permission checks for public endpoints
        if any(path.startswith(endpoint) for endpoint in self.PUBLIC_ENDPOINTS):
            return None
        
        # Skip RBAC for login/signup endpoints
        if any(path == endpoint or path.startswith(endpoint) for endpoint in self.BYPASS_RBAC_ENDPOINTS):
            return None
        
        # Skip RBAC checks for non-API requests
        if not path.startswith('/api/') and not path.startswith('/user/'):
            return None
        
        # Check authentication
        if not request.user.is_authenticated:
            # Let Django's authentication system handle this
            return None
        
        # Get user's role with robust error handling
        user_role = None
        try:
            if hasattr(request.user, 'rbac_role'):
                user_role = request.user.rbac_role
        except Exception as e:
            # Log error but continue
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"Error accessing user RBAC role: {e}")
        
        # If user doesn't have a UserRole, create default role
        if not user_role:
            try:
                from label_studio.core.models.rbac import UserRole
                user_role, created = UserRole.objects.get_or_create(
                    user=request.user,
                    defaults={'role': 'annotator'}
                )
                if created:
                    logger.info(f"Created default UserRole for user {request.user.username}")
            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"Failed to create UserRole for user {request.user.username}: {e}")
                # Continue without role - let view handle permission check
                return None
        
        # Store user role in request for use in views
        request.user_role = user_role
        
        # Check if endpoint has role requirements
        if hasattr(view_func, 'required_roles'):
            if not self._check_role_permission(user_role, view_func.required_roles):
                raise PermissionDenied(
                    f"User does not have required role. "
                    f"Required: {view_func.required_roles}, "
                    f"User role: {user_role.role}"
                )
        
        # Check if endpoint requires project membership
        if hasattr(view_func, 'requires_project_membership'):
            project_id = view_kwargs.get('project_id') or request.GET.get('project_id')
            if project_id:
                if not self._check_project_membership(user_role, project_id):
                    raise PermissionDenied(
                        f"User is not a member of project {project_id}"
                    )
        
        return None
    
    def _check_role_permission(self, user_role, required_roles):
        """
        Check if user has one of the required roles.
        
        Args:
            user_role: UserRole instance
            required_roles: List of role strings that are allowed
        
        Returns:
            bool: True if user has required role
        """
        from label_studio.core.models.rbac import Role
        
        # Admins have access to everything
        if user_role.role == Role.ADMIN.value:
            return True
        
        # Check if user's role is in required roles
        return user_role.role in required_roles
    
    def _check_project_membership(self, user_role, project_id):
        """
        Check if user is a member of the specified project.
        
        Args:
            user_role: UserRole instance
            project_id: ID of the project to check
        
        Returns:
            bool: True if user is a project member
        """
        from label_studio.core.models.rbac import Role, ProjectMembership
        
        # Admins have access to all projects
        if user_role.role == Role.ADMIN.value:
            return True
        
        # Check for project membership
        try:
            membership = ProjectMembership.objects.get(
                user_role=user_role,
                project_id=project_id,
                is_active=True
            )
            return True
        except ProjectMembership.DoesNotExist:
            return False


def require_roles(*roles):
    """
    Decorator to specify required roles for a view.
    
    Usage:
        @require_roles('admin', 'project_manager')
        def my_view(request):
            ...
    
    Args:
        *roles: Role strings that are allowed to access this view
    
    Returns:
        Decorated view function
    """
    def decorator(view_func):
        view_func.required_roles = roles
        return view_func
    return decorator


def require_project_membership(view_func):
    """
    Decorator to require project membership for a view.
    
    Usage:
        @require_project_membership
        def my_view(request, project_id):
            ...
    
    Returns:
        Decorated view function
    """
    view_func.requires_project_membership = True
    return view_func


def check_user_permission(user, permission_name):
    """
    Check if user has a specific permission.
    
    Args:
        user: User instance
        permission_name: Permission string (e.g., 'create_project', 'review_t2')
    
    Returns:
        bool: True if user has permission
    """
    if not user.is_authenticated:
        return False
    
    try:
        user_role = user.rbac_role
    except Exception:
        return False
    
    # Permission mapping
    PERMISSION_MAP = {
        'create_project': ['admin'],
        'delete_project': ['admin'],
        'edit_project': ['admin', 'project_manager'],
        'view_all_projects': ['admin'],
        'add_user_to_project': ['admin', 'project_manager'],
        'remove_user_from_project': ['admin', 'project_manager'],
        'assign_role': ['admin', 'project_manager'],
        'review_t1': ['admin', 'project_manager', 'team_lead'],
        'review_t2': ['admin', 'project_manager'],
        'approve_task_t1': ['admin', 'project_manager', 'team_lead'],
        'approve_task_t2': ['admin', 'project_manager'],
        'reject_task_t1': ['admin', 'project_manager', 'team_lead'],
        'reject_task_t2': ['admin', 'project_manager'],
        'skip_review': ['admin', 'project_manager'],
        'annotate': ['admin', 'project_manager', 'team_lead', 'annotator'],
        'view_analytics': ['admin', 'project_manager', 'team_lead', 'annotator'],
        'view_all_analytics': ['admin'],
        'view_project_analytics': ['admin', 'project_manager'],
        'view_team_analytics': ['admin', 'project_manager', 'team_lead'],
    }
    
    # Admins have all permissions
    if user_role.role == 'admin':
        return True
    
    # Check specific permission
    allowed_roles = PERMISSION_MAP.get(permission_name, [])
    return user_role.role in allowed_roles


def get_user_effective_role(user, project_id=None):
    """
    Get user's effective role, considering project-specific overrides.
    
    Args:
        user: User instance
        project_id: Optional project ID to get project-specific role
    
    Returns:
        str: User's effective role string
    """
    try:
        user_role = user.rbac_role
    except Exception:
        return 'annotator'
    
    # If no project specified, return base role
    if not project_id:
        return user_role.role
    
    # Check for project-specific role override
    from label_studio.core.models.rbac import ProjectMembership
    
    try:
        membership = ProjectMembership.objects.get(
            user_role=user_role,
            project_id=project_id,
            is_active=True
        )
        return membership.role_in_project
    except ProjectMembership.DoesNotExist:
        return user_role.role