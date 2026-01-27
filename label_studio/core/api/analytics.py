"""
API ViewSets for Analytics Dashboards

Handles metrics calculation and dashboard data for
Admin, Project Manager, Team Lead, and Annotator roles.
"""

from django.db.models import Count, Avg, Sum, F, Q
from django.db.models.functions import TruncDate, TruncDay
from django.utils import timezone
from datetime import timedelta
from rest_framework import viewsets, status, decorators, permissions
from rest_framework.decorators import action
from rest_framework.response import Response

from core.middleware.rbac import require_roles
from core.models import Role, UserRole, ProjectMembership, UserPerformanceMetrics, ProjectMetrics, SystemMetrics, SkillPerformance, ActivityLog
from core.models import TaskAssignment, TaskReview, TaskWorkflowState
from core.serializers.analytics import (
    UserPerformanceMetricsSerializer,
    ProjectMetricsSerializer,
    SystemMetricsSerializer,
    SkillPerformanceSerializer,
    ActivityLogSerializer,
    AnnotatorDashboardSerializer,
    TeamLeadDashboardSerializer,
    ProjectManagerDashboardSerializer,
    AdminDashboardSerializer,
)


class AnnotatorDashboardViewSet(viewsets.ViewSet):
    """
    ViewSet for annotator dashboard.
    
    Shows personal stats, task queue, and feedback received.
    """
    
    @action(detail=False, methods=['get'])
    @decorators.permission_classes([])
    def my_dashboard(self, request):
        """Get current user's annotator dashboard data"""
        user = request.user
        
        # Check if user is annotator
        from core.models import UserRole
        try:
            user_role = UserRole.objects.get(user=user)
            if user_role.role != Role.ANNOTATOR:
                return Response(
                    {'error': 'Dashboard is for annotators only'},
                    status=status.HTTP_403_FORBIDDEN
                )
        except UserRole.DoesNotExist:
            return Response(
                {'error': 'User role not found'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Get tasks in queue
        my_queue = TaskAssignment.objects.filter(
            assigned_to=user,
            status__in=['pending', 'in_progress']
        ).order_by('priority', '-assigned_at')
        
        # Get completed tasks count
        from tasks.models import Task
        completed_tasks = TaskAssignment.objects.filter(
            assigned_to=user,
            status='completed'
        ).count()
        
        # Get submitted tasks count
        submitted_tasks = TaskAssignment.objects.filter(
            assigned_to=user,
            status='reassigned'
        ).count()
        
        # Calculate acceptance rate
        total_attempts = completed_tasks + submitted_tasks
        acceptance_rate = (completed_tasks / total_attempts * 100) if total_attempts > 0 else 100.0
        
        # Get recent feedback from rejected tasks
        recent_rejections = TaskReview.objects.filter(
            task__assignments__assigned_to=user,
            action='rejected'
        ).order_by('-created_at')[:10]
        
        feedback_list = []
        for rejection in recent_rejections:
            feedback_list.append({
                'task_id': rejection.task.id,
                'feedback': rejection.feedback,
                'reviewer': rejection.reviewer.username if rejection.reviewer else 'System',
                'stage': rejection.review_stage,
                'created_at': rejection.created_at
            })
        
        # Calculate average time per task
        avg_time = UserPerformanceMetrics.objects.filter(user=user).aggregate(
            avg_time=Avg('total_annotation_time')
        )
        avg_time_minutes = round(avg_time['avg_time'] / 60, 2) if avg_time['avg_time'] else 0
        
        # Get skills to improve (from rejections)
        skills_to_improve = []
        for rejection in recent_rejections:
            if rejection.feedback_data and 'skills' in rejection.feedback_data:
                for skill in rejection.feedback_data['skills']:
                    if skill not in skills_to_improve:
                        skills_to_improve.append(skill)
        
        data = {
            'tasks_completed': completed_tasks,
            'tasks_in_queue': my_queue.count(),
            'tasks_submitted': submitted_tasks,
            'acceptance_rate': round(acceptance_rate, 2),
            'avg_time_per_task': avg_time_minutes,
            'recent_feedback': feedback_list,
            'skills_to_improve': skills_to_improve[:5]  # Top 5 skills to improve
        }
        
        serializer = AnnotatorDashboardSerializer(data)
        return Response(serializer.data)


class TeamLeadDashboardViewSet(viewsets.ViewSet):
    """
    ViewSet for team lead dashboard.
    
    Shows annotator performance, review queue, and rejection rate.
    """
    
    @action(detail=False, methods=['get'])
    @decorators.permission_classes([])
    def my_dashboard(self, request):
        """Get current user's team lead dashboard data"""
        user = request.user
        
        # Check if user is team lead
        from core.models import UserRole
        try:
            user_role = UserRole.objects.get(user=user)
            if user_role.role != Role.TEAM_LEAD:
                return Response(
                    {'error': 'Dashboard is for team leads only'},
                    status=status.HTTP_403_FORBIDDEN
                )
        except UserRole.DoesNotExist:
            return Response(
                {'error': 'User role not found'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Get pending reviews (tasks submitted for T1)
        pending_reviews = TaskReview.objects.filter(
            reviewer=user,
            action__isnull=True,  # Not yet reviewed
            review_stage='t1'
        ).count()
        
        # Calculate average review time
        avg_review_time = TaskReview.objects.filter(
            reviewer=user,
            review_stage='t1'
        ).aggregate(avg_time=Avg('created_at'))
        avg_review_minutes = 0
        
        # Calculate rejection rate
        total_reviews = TaskReview.objects.filter(
            reviewer=user,
            review_stage='t1'
        ).count()
        rejected_reviews = TaskReview.objects.filter(
            reviewer=user,
            review_stage='t1',
            action='rejected'
        ).count()
        rejection_rate = (rejected_reviews / total_reviews * 100) if total_reviews > 0 else 0.0
        
        # Get annotators under this team lead
        from django.contrib.auth import get_user_model
        User = get_user_model()
        annotators = User.objects.filter(
            user_role__role=Role.ANNOTATOR,
            project_memberships__project__memberships__user=user
        ).distinct()
        
        # Get top annotators by performance
        top_annotators = []
        for annotator in annotators:
            metrics = UserPerformanceMetrics.objects.filter(
                user=annotator
            ).order_by('-tasks_completed')[:5]
            
            for metric in metrics:
                top_annotators.append({
                    'username': annotator.username,
                    'tasks_completed': metric.tasks_completed,
                    'acceptance_rate': float(metric.acceptance_rate),
                    'avg_time': metric.avg_annotation_time,
                })
                break
        
        data = {
            'pending_reviews': pending_reviews,
            'avg_review_time': avg_review_minutes,
            'rejection_rate': round(rejection_rate, 2),
            'tasks_rejected': rejected_reviews,
            'top_annotators': top_annotators,
        }
        
        serializer = TeamLeadDashboardSerializer(data)
        return Response(serializer.data)


class ProjectManagerDashboardViewSet(viewsets.ViewSet):
    """
    ViewSet for project manager dashboard.
    
    Shows project metrics, team performance, quality, and velocity.
    """
    
    @action(detail=False, methods=['get'])
    @decorators.permission_classes([])
    def my_dashboard(self, request):
        """Get current user's project manager dashboard data"""
        user = request.user
        
        # Check if user is project manager
        from core.models import UserRole
        try:
            user_role = UserRole.objects.get(user=user)
            if user_role.role not in [Role.PROJECT_MANAGER, Role.ADMIN]:
                return Response(
                    {'error': 'Dashboard is for project managers and admins only'},
                    status=status.HTTP_403_FORBIDDEN
                )
        except UserRole.DoesNotExist:
            return Response(
                {'error': 'User role not found'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Get projects managed by this user
        from core.models import ProjectMembership
        managed_projects = ProjectMembership.objects.filter(
            user_role__user=user,
            role_in_project='project_manager'
        ).values_list('project_id', flat=True)
        
        # Get project metrics
        project_metrics_list = []
        for project_id in managed_projects:
            project_metrics = ProjectMetrics.objects.filter(project_id=project_id).first()
            if project_metrics:
                serializer = ProjectMetricsSerializer(project_metrics)
                project_metrics_list.append(serializer.data)
        
        # Aggregate team performance
        team_performance = []
        for project_id in managed_projects:
            user_metrics = UserPerformanceMetrics.objects.filter(
                project_id=project_id
            ).order_by('-tasks_completed')[:10]
            
            for metric in user_metrics:
                team_performance.append({
                    'username': metric.user.username,
                    'role': metric.user_role.role,
                    'tasks_completed': metric.tasks_completed,
                    'acceptance_rate': float(metric.acceptance_rate),
                    'rejections': metric.tasks_rejected,
                })
        
        # Calculate velocity metrics
        total_tasks_completed = sum(m['total_tasks'] for m in project_metrics_list)
        total_hours_spent = sum(m['total_hours_spent'] for m in project_metrics_list)
        tasks_per_day = 0.0
        if total_hours_spent > 0:
            tasks_per_day = round(total_tasks_completed / (total_hours_spent / 24), 2)
        
        data = {
            'total_tasks': total_tasks_completed,
            'completed_tasks': sum(m['completed_tasks'] for m in project_metrics_list),
            'tasks_in_progress': sum(m['pending_tasks'] for m in project_metrics_list),
            'projects_count': len(project_metrics_list),
            'team_performance': team_performance,
            'tasks_per_day': tasks_per_day,
            'total_hours': total_hours_spent,
            'project_metrics': project_metrics_list,
        }
        
        serializer = ProjectManagerDashboardSerializer(data)
        return Response(serializer.data)


class AdminDashboardViewSet(viewsets.ViewSet):
    """
    ViewSet for admin dashboard.
    
    Shows platform-wide metrics, user activity, project health, and revenue.
    """
    
    @action(detail=False, methods=['get'])
    @decorators.permission_classes([])
    def platform_dashboard(self, request):
        """Get platform-wide admin dashboard data"""
        user = request.user
        
        # Check if user is admin
        from core.models import UserRole
        try:
            user_role = UserRole.objects.get(user=user)
            if user_role.role != Role.ADMIN:
                return Response(
                    {'error': 'Dashboard is for admins only'},
                    status=status.HTTP_403_FORBIDDEN
                )
        except UserRole.DoesNotExist:
            return Response(
                {'error': 'User role not found'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Get system metrics
        system_metrics = SystemMetrics.objects.first()
        
        if not system_metrics:
            # Calculate metrics if not cached
            self._calculate_system_metrics()
            system_metrics = SystemMetrics.objects.first()
        
        serializer = SystemMetricsSerializer(system_metrics)
        data = serializer.data
        
        # Add recent activity
        now = timezone.now()
        last_24h = now - timedelta(hours=24)
        
        recent_activity = ActivityLog.objects.filter(
            created_at__gte=last_24h
        ).order_by('-created_at')[:20]
        
        activity_serializer = ActivityLogSerializer(recent_activity, many=True)
        data['recent_activity'] = activity_serializer.data
        
        return Response(data)
    
    def _calculate_system_metrics(self):
        """Calculate system-wide metrics and cache them"""
        from django.contrib.auth import get_user_model
        User = get_user_model()
        
        # User metrics
        total_users = User.objects.count()
        active_users_24h = ActivityLog.objects.filter(
            action_type='login',
            created_at__gte=timezone.now() - timedelta(hours=24)
        ).values('user').distinct().count()
        active_users_7d = ActivityLog.objects.filter(
            action_type='login',
            created_at__gte=timezone.now() - timedelta(days=7)
        ).values('user').distinct().count()
        
        # Project metrics
        from projects.models import Project
        total_projects = Project.objects.count()
        active_projects = Project.objects.filter(
            created_at__gte=timezone.now() - timedelta(days=7)
        ).count()
        
        # Task metrics
        from tasks.models import Task
        total_tasks = Task.objects.count()
        completed_tasks = TaskAssignment.objects.filter(status='completed').count()
        in_progress_tasks = TaskAssignment.objects.filter(status='in_progress').count()
        
        # Activity metrics (last 24h)
        last_24h = timezone.now() - timedelta(hours=24)
        annotations_last_24h = TaskAssignment.objects.filter(
            completed_at__gte=last_24h
        ).count()
        reviews_last_24h = TaskReview.objects.filter(
            created_at__gte=last_24h
        ).count()
        assignments_last_24h = TaskAssignment.objects.filter(
            assigned_at__gte=last_24h
        ).count()
        
        # Quality metrics
        total_reviews = TaskReview.objects.count()
        accepted_reviews = TaskReview.objects.filter(action='approved').count()
        quality_score = (accepted_reviews / total_reviews * 100) if total_reviews > 0 else 100.0
        acceptance_rate = quality_score
        
        # Cost/revenue metrics
        total_hours = UserPerformanceMetrics.objects.aggregate(
            total_hours=Sum('total_annotation_time')
        )['total_hours'] or 0
        total_hours = total_hours / 3600  # Convert seconds to hours
        
        # Calculate total cost (sum of all user pay rates * hours)
        user_roles = UserRole.objects.all()
        total_cost = sum(ur.pay_rate or 0 for ur in user_roles)
        
        # Estimate revenue (completed tasks * estimated value per task)
        estimated_revenue = completed_tasks * 10.0  # Assuming $10 per task
        
        # Create or update system metrics
        SystemMetrics.objects.update_or_create(
            pk=1,  # Single system metrics record
            defaults={
                'total_users': total_users,
                'active_users_24h': active_users_24h,
                'active_users_7d': active_users_7d,
                'total_projects': total_projects,
                'active_projects': active_projects,
                'total_tasks': total_tasks,
                'completed_tasks': completed_tasks,
                'in_progress_tasks': in_progress_tasks,
                'overall_quality_score': round(quality_score, 2),
                'avg_acceptance_rate': round(acceptance_rate, 2),
                'annotations_last_24h': annotations_last_24h,
                'reviews_last_24h': reviews_last_24h,
                'assignments_last_24h': assignments_last_24h,
                'total_cost': round(total_cost, 2),
                'estimated_revenue': round(estimated_revenue, 2),
                'period_start': last_24h,
                'period_end': timezone.now(),
            }
        )
    
    @action(detail=False, methods=['post'])
    def recalculate_metrics(self, request):
        """Manually trigger metrics recalculation"""
        # Check if admin
        from core.models import UserRole
        try:
            user_role = UserRole.objects.get(user=request.user)
            if user_role.role != Role.ADMIN:
                return Response(
                    {'error': 'Only admins can recalculate metrics'},
                    status=status.HTTP_403_FORBIDDEN
                )
        except UserRole.DoesNotExist:
            return Response(
                {'error': 'User role not found'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        self._calculate_system_metrics()
        return Response({'message': 'Metrics recalculated successfully'})


class MetricsViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Generic viewset for accessing metrics models.
    
    Provides direct access to metrics tables.
    """
    
    def get_queryset(self):
        """Filter queryset based on user role"""
        user = self.request.user
        action = self.action
        
        if action == 'list':
            queryset = self.queryset
        else:
            queryset = self.queryset
        
        # Filter by user role
        from core.models import UserRole
        try:
            user_role = UserRole.objects.get(user=user)
            
            # Annotators can only see their own metrics
            if user_role.role == Role.ANNOTATOR:
                queryset = queryset.filter(user=user)
            
            # Team leads can see their team's metrics
            elif user_role.role == Role.TEAM_LEAD:
                # Get projects they manage
                from core.models import ProjectMembership
                managed_projects = ProjectMembership.objects.filter(
                    user_role__user=user,
                    role_in_project='team_lead'
                ).values_list('project_id', flat=True)
                queryset = queryset.filter(project_id__in=managed_projects)
            
            # PMs can see their project's metrics
            elif user_role.role == Role.PROJECT_MANAGER:
                managed_projects = ProjectMembership.objects.filter(
                    user_role__user=user,
                    role_in_project='project_manager'
                ).values_list('project_id', flat=True)
                queryset = queryset.filter(project_id__in=managed_projects)
            
            # Admins see everything
            # queryset = queryset (no filtering)
            
        except UserRole.DoesNotExist:
            pass
        
        return queryset


class UserPerformanceMetricsViewSet(MetricsViewSet):
    """ViewSet for user performance metrics"""
    
    queryset = UserPerformanceMetrics.objects.all()
    serializer_class = UserPerformanceMetricsSerializer
    
    @action(detail=False, methods=['get'])
    def by_user(self, request):
        """Get metrics for specific user"""
        user_id = request.query_params.get('user_id')
        if not user_id:
            return Response(
                {'error': 'user_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        metrics = self.queryset.filter(user_id=user_id)
        page = self.paginate_queryset(metrics)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_project(self, request):
        """Get metrics for all users in project"""
        project_id = request.query_params.get('project_id')
        if not project_id:
            return Response(
                {'error': 'project_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        metrics = self.queryset.filter(project_id=project_id)
        page = self.paginate_queryset(metrics)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)


class ProjectMetricsViewSet(MetricsViewSet):
    """ViewSet for project metrics"""
    
    queryset = ProjectMetrics.objects.all()
    serializer_class = ProjectMetricsSerializer


class SystemMetricsViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for system metrics (Admin only)"""
    
    queryset = SystemMetrics.objects.all()
    serializer_class = SystemMetricsSerializer
    
    def get_permissions(self):
        """Only admins can view system metrics"""
        try:
            user_role = UserRole.objects.get(user=self.request.user)
            if user_role.role == Role.ADMIN:
                return []
        except UserRole.DoesNotExist:
            pass
        return [permissions.IsAdminUser]


class SkillPerformanceViewSet(MetricsViewSet):
    """ViewSet for skill performance metrics"""
    
    queryset = SkillPerformance.objects.all()
    serializer_class = SkillPerformanceSerializer
    
    @action(detail=False, methods=['get'])
    def by_user(self, request):
        """Get skill performance for specific user"""
        user_id = request.query_params.get('user_id')
        if not user_id:
            return Response(
                {'error': 'user_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        metrics = self.queryset.filter(user_id=user_id)
        page = self.paginate_queryset(metrics)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_skill(self, request):
        """Get performance for specific skill across all users"""
        skill_name = request.query_params.get('skill_name')
        if not skill_name:
            return Response(
                {'error': 'skill_name parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        metrics = self.queryset.filter(skill_name=skill_name)
        page = self.paginate_queryset(metrics)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)


class ActivityLogViewSet(MetricsViewSet):
    """ViewSet for activity logs"""
    
    queryset = ActivityLog.objects.all()
    serializer_class = ActivityLogSerializer
    
    @action(detail=False, methods=['get'])
    def by_user(self, request):
        """Get activity for specific user"""
        user_id = request.query_params.get('user_id')
        if not user_id:
            return Response(
                {'error': 'user_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        logs = self.queryset.filter(user_id=user_id)
        page = self.paginate_queryset(logs)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def recent(self, request):
        """Get recent activity across platform"""
        hours = int(request.query_params.get('hours', 24))
        since = timezone.now() - timedelta(hours=hours)
        
        logs = self.queryset.filter(created_at__gte=since)
        page = self.paginate_queryset(logs)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)