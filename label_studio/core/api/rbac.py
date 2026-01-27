"""
RBAC API ViewSets

These viewsets handle API endpoints for user management, role assignment,
project membership, and free pool operations.
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _

from core.models import Role, UserRole, ProjectMembership, FreePool
from core.serializers.rbac import (
    UserRoleSerializer,
    UserRoleCreateSerializer,
    UserRoleUpdateSerializer,
    ProjectMembershipSerializer,
    ProjectMembershipCreateSerializer,
    FreePoolSerializer,
    RoleChangeSerializer,
    BulkUserUploadSerializer,
)
from core.middleware.rbac import (
    require_roles,
    check_user_permission,
    get_user_effective_role,
)

User = get_user_model()


class UserRoleViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing user roles.
    
    Endpoints:
    - GET /api/users/roles/ - List all users with roles
    - POST /api/users/roles/ - Create new user with role (Admin/PM only)
    - GET /api/users/roles/{id}/ - Get user role details
    - PUT /api/users/roles/{id}/ - Update user role (Admin/PM only)
    - PATCH /api/users/roles/{id}/ - Partial update (Admin/PM only)
    - DELETE /api/users/roles/{id}/ - Delete user (Admin only)
    """
    
    queryset = UserRole.objects.select_related('user').all()
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        """Return appropriate serializer based on action"""
        if self.action == 'create':
            return UserRoleCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return UserRoleUpdateSerializer
        return UserRoleSerializer
    
    def get_queryset(self):
        """Filter queryset based on user role"""
        user = self.request.user
        user_role = get_user_effective_role(user)
        
        # Admins can see all users
        if user_role == Role.ADMIN.value:
            return self.queryset
        
        # Project Managers can see users in their projects
        if user_role == Role.PROJECT_MANAGER.value:
            # Get project IDs where user is a PM
            pm_projects = ProjectMembership.objects.filter(
                user_role__user=user,
                role_in_project__in=[Role.PROJECT_MANAGER.value, Role.ADMIN.value]
            ).values_list('project_id', flat=True)
            
            # Get users in those projects
            user_ids = ProjectMembership.objects.filter(
                project_id__in=pm_projects
            ).values_list('user_role__user_id', flat=True)
            
            return self.queryset.filter(user_id__in=user_ids)
        
        # Team Leads can see annotators in their projects
        if user_role == Role.TEAM_LEAD.value:
            tl_projects = ProjectMembership.objects.filter(
                user_role__user=user,
                role_in_project=Role.TEAM_LEAD.value
            ).values_list('project_id', flat=True)
            
            # Get annotators in those projects
            user_ids = ProjectMembership.objects.filter(
                project_id__in=tl_projects,
                role_in_project=Role.ANNOTATOR.value
            ).values_list('user_role__user_id', flat=True)
            
            return self.queryset.filter(user_id__in=user_ids)
        
        # Annotators can only see themselves
        return self.queryset.filter(user=user)
    
    @require_roles('admin', 'project_manager')
    def create(self, request, *args, **kwargs):
        """Create new user with role (Admin/PM only)"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)
    
    @require_roles('admin', 'project_manager')
    def update(self, request, *args, **kwargs):
        """Update user role (Admin/PM only)"""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        
        # Check if user has permission to change role
        new_role = request.data.get('role')
        if new_role:
            if not instance.can_assign_role(new_role):
                return Response(
                    {'error': 'You cannot assign a role higher than or equal to your own.'},
                    status=status.HTTP_403_FORBIDDEN
                )
        
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)
    
    @require_roles('admin')
    def destroy(self, request, *args, **kwargs):
        """Delete user (Admin only)"""
        return super().destroy(request, *args, **kwargs)
    
    @action(detail=False, methods=['post'])
    def bulk_upload(self, request):
        """
        Bulk upload users from CSV.
        
        POST /api/users/roles/bulk_upload/
        Body: { file: <csv_file>, send_invitations: true }
        """
        if not check_user_permission(request.user, 'assign_role'):
            return Response(
                {'error': 'You do not have permission to add users.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = BulkUserUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Parse CSV
        success_rows, error_rows, duplicates = serializer.parse_csv()
        
        # Create users
        created_users = []
        for user_data in success_rows:
            # Remove row from data
            row = user_data.pop('row')
            
            try:
                # Create user
                user_role = UserRoleCreateSerializer(data=user_data)
                user_role.is_valid(raise_exception=True)
                created_user = user_role.save()
                created_users.append({
                    'row': row,
                    'username': created_user.user.username,
                    'email': created_user.user.email,
                    'role': created_user.role,
                })
            except Exception as e:
                error_rows.append({
                    'row': row,
                    'data': user_data,
                    'error': str(e)
                })
        
        # Send invitations if requested
        invitations_sent = []
        if serializer.validated_data['send_invitations']:
            # TODO: Implement email invitation logic
            # This would use Django's send_mail or a notification service
            invitations_sent = [u['email'] for u in created_users]
        
        return Response({
            'summary': {
                'total_rows': len(success_rows) + len(error_rows) + len(duplicates),
                'created': len(created_users),
                'errors': len(error_rows),
                'duplicates': len(duplicates),
                'invitations_sent': len(invitations_sent),
            },
            'created_users': created_users,
            'error_rows': error_rows,
            'duplicates': duplicates,
            'invitations_sent': invitations_sent,
        })
    
    @action(detail=True, methods=['post'])
    def change_role(self, request, pk=None):
        """
        Change user's role.
        
        POST /api/users/roles/{id}/change_role/
        Body: { new_role: 'team_lead', project_id: optional }
        """
        user_role = self.get_object()
        
        if not check_user_permission(request.user, 'assign_role'):
            return Response(
                {'error': 'You do not have permission to change roles.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = RoleChangeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        new_role = serializer.validated_data['new_role']
        
        # Check if requester can assign this role
        request_user_role = UserRole.objects.get(user=request.user)
        if not request_user_role.can_assign_role(new_role):
            return Response(
                {'error': 'You cannot assign a role higher than or equal to your own.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Check if user_role can be assigned this role
        if not user_role.can_assign_role(new_role):
            return Response(
                {'error': 'Target user cannot be assigned a role higher than their current role.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Change role
        project_id = serializer.validated_data.get('project_id')
        
        if project_id:
            # Change role in specific project
            try:
                membership = ProjectMembership.objects.get(
                    user_role=user_role,
                    project_id=project_id
                )
                membership.role_in_project = new_role
                membership.save()
            except ProjectMembership.DoesNotExist:
                return Response(
                    {'error': 'User is not a member of this project.'},
                    status=status.HTTP_404_NOT_FOUND
                )
        else:
            # Change base role
            user_role.role = new_role
            user_role.save()
        
        return Response({
            'message': 'Role changed successfully',
            'new_role': new_role,
        })


class ProjectMembershipViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing project memberships.
    
    Endpoints:
    - GET /api/projects/memberships/ - List all project memberships
    - POST /api/projects/memberships/ - Add user to project (Admin/PM only)
    - GET /api/projects/memberships/{id}/ - Get membership details
    - PUT /api/projects/memberships/{id}/ - Update membership (Admin/PM only)
    - DELETE /api/projects/memberships/{id}/ - Remove user from project (Admin/PM only)
    """
    
    queryset = ProjectMembership.objects.select_related(
        'user_role__user', 'project', 'added_by'
    ).all()
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        """Return appropriate serializer based on action"""
        if self.action == 'create':
            return ProjectMembershipCreateSerializer
        return ProjectMembershipSerializer
    
    def get_queryset(self):
        """Filter queryset based on user role and project"""
        user = self.request.user
        user_role = get_user_effective_role(user)
        
        # Filter by project if specified
        project_id = self.request.query_params.get('project_id')
        if project_id:
            queryset = self.queryset.filter(project_id=project_id)
        else:
            queryset = self.queryset
        
        # Admins can see all memberships
        if user_role == Role.ADMIN.value:
            return queryset
        
        # Project Managers can see memberships in their projects
        if user_role == Role.PROJECT_MANAGER.value:
            pm_projects = ProjectMembership.objects.filter(
                user_role__user=user,
                role_in_project__in=[Role.PROJECT_MANAGER.value, Role.ADMIN.value]
            ).values_list('project_id', flat=True)
            return queryset.filter(project_id__in=pm_projects)
        
        # Team Leads can see memberships in their projects
        if user_role == Role.TEAM_LEAD.value:
            tl_projects = ProjectMembership.objects.filter(
                user_role__user=user,
                role_in_project=Role.TEAM_LEAD.value
            ).values_list('project_id', flat=True)
            return queryset.filter(project_id__in=tl_projects)
        
        # Annotators can only see their own memberships
        return queryset.filter(user_role__user=user)
    
    @require_roles('admin', 'project_manager')
    def create(self, request, *args, **kwargs):
        """Add user to project (Admin/PM only)"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Set added_by to current user
        serializer.validated_data['added_by'] = request.user
        
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)
    
    @require_roles('admin', 'project_manager')
    def update(self, request, *args, **kwargs):
        """Update project membership (Admin/PM only)"""
        return super().update(request, *args, **kwargs)
    
    @require_roles('admin', 'project_manager')
    def destroy(self, request, *args, **kwargs):
        """Remove user from project (Admin/PM only)"""
        return super().destroy(request, *args, **kwargs)
    
    @action(detail=False, methods=['get'])
    def by_project(self, request):
        """
        Get all memberships for a specific project.
        
        GET /api/projects/memberships/by_project/?project_id=1
        """
        project_id = request.query_params.get('project_id')
        if not project_id:
            return Response(
                {'error': 'project_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        memberships = self.queryset.filter(project_id=project_id, is_active=True)
        serializer = self.get_serializer(memberships, many=True)
        return Response(serializer.data)


class FreePoolViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for browsing the free pool of available users.
    
    Endpoints:
    - GET /api/users/free_pool/ - List all available users
    - GET /api/users/free_pool/{id}/ - Get user details from free pool
    """
    
    queryset = FreePool.objects.select_related('user_role__user').all()
    permission_classes = [IsAuthenticated]
    serializer_class = FreePoolSerializer
    
    def get_queryset(self):
        """Filter queryset based on skills and availability"""
        queryset = self.queryset.filter(is_available=True)
        
        # Filter by skills
        skills = self.request.query_params.get('skills')
        if skills:
            skills_list = [s.strip() for s in skills.split(',')]
            for skill in skills_list:
                queryset = queryset.filter(skills__contains=skill)
        
        # Filter by role
        role = self.request.query_params.get('role')
        if role:
            queryset = queryset.filter(user_role__role=role)
        
        # Filter by availability
        availability = self.request.query_params.get('availability')
        if availability:
            queryset = queryset.filter(user_role__availability=availability)
        
        return queryset
    
    @action(detail=False, methods=['get'])
    def search(self, request):
        """
        Search free pool by skills, role, availability.
        
        GET /api/users/free_pool/search/?skills=LiDAR,3D&role=annotator
        """
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def add_to_project(self, request, pk=None):
        """
        Add user from free pool to a project.
        
        POST /api/users/free_pool/{id}/add_to_project/
        Body: { project_id: 1, role_in_project: 'annotator' }
        """
        if not check_user_permission(request.user, 'add_user_to_project'):
            return Response(
                {'error': 'You do not have permission to add users to projects.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        free_pool_user = self.get_object()
        project_id = request.data.get('project_id')
        role_in_project = request.data.get('role_in_project', free_pool_user.user_role.role)
        
        if not project_id:
            return Response(
                {'error': 'project_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check if already a member
        if ProjectMembership.objects.filter(
            user_role=free_pool_user.user_role,
            project_id=project_id,
            is_active=True
        ).exists():
            return Response(
                {'error': 'User is already a member of this project.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Add to project
        membership = ProjectMembership.objects.create(
            project_id=project_id,
            user_role=free_pool_user.user_role,
            role_in_project=role_in_project,
            added_by=request.user,
        )
        
        # Update free pool current project IDs
        current_projects = free_pool_user.current_project_ids or []
        if project_id not in current_projects:
            current_projects.append(project_id)
            free_pool_user.current_project_ids = current_projects
            free_pool_user.save()
        
        serializer = ProjectMembershipSerializer(membership)
        return Response(serializer.data, status=status.HTTP_201_CREATED)