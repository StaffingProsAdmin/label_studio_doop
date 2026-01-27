"""
API ViewSets for Workflow System

Handles task workflow state transitions, reviews,
assignments, and task queues.
"""

from django.db import transaction
from django.utils import timezone
from rest_framework import viewsets, status, decorators
from rest_framework.decorators import action
from rest_framework.response import Response

from core.middleware.rbac import require_roles, require_project_membership
from core.models import TaskReview, WorkflowHistory, TaskAssignment, TaskWorkflowState, Role
from core.serializers.workflow import (
    TaskReviewSerializer,
    TaskReviewCreateSerializer,
    WorkflowHistorySerializer,
    TaskAssignmentSerializer,
    TaskAssignmentCreateSerializer,
    TaskAssignmentUpdateSerializer,
    TaskWorkflowTransitionSerializer,
    BulkTaskAssignmentSerializer,
    TaskQueueSerializer,
)


class TaskWorkflowViewSet(viewsets.ViewSet):
    """
    ViewSet for task workflow state transitions.
    
    Handles submit, approve, reject, reassign, and skip_review actions.
    """
    
    @action(detail=True, methods=['post'])
    @decorators.permission_classes([])
    def transition(self, request, pk=None):
        """
        Perform workflow state transition on a task.
        
        Actions:
        - submit: Submit annotation for review (annotator)
        - approve: Approve task at review stage (T1/T2)
        - reject: Reject task with feedback (T1/T2)
        - skip_review: Skip T1 review (T2 only)
        - reassign: Reassign task to another user (PM/Admin)
        """
        serializer = TaskWorkflowTransitionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        action = serializer.validated_data['action']
        task_id = pk
        user = request.user
        
        try:
            from tasks.models import Task
            task = Task.objects.get(pk=task_id)
        except Task.DoesNotExist:
            return Response(
                {'error': 'Task not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Get user's effective role
        from core.models import UserRole
        try:
            user_role = UserRole.objects.get(user=user)
        except UserRole.DoesNotExist:
            return Response(
                {'error': 'User role not found'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Execute action based on request
        with transaction.atomic():
            if action == 'submit':
                result = self._submit_task(task, user, user_role)
            elif action == 'approve':
                result = self._approve_task(task, user, user_role, serializer.validated_data)
            elif action == 'reject':
                result = self._reject_task(task, user, user_role, serializer.validated_data)
            elif action == 'skip_review':
                result = self._skip_review(task, user, user_role)
            elif action == 'reassign':
                result = self._reassign_task(task, user, user_role, serializer.validated_data)
            else:
                return Response(
                    {'error': f'Unknown action: {action}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        return result
    
    def _submit_task(self, task, user, user_role):
        """Submit task for T1 review"""
        # Check if user is annotator
        if user_role.role != Role.ANNOTATOR:
            return Response(
                {'error': 'Only annotators can submit tasks'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Check if task is assigned to user
        try:
            assignment = TaskAssignment.objects.get(
                task=task,
                assigned_to=user,
                status='pending'
            )
            assignment.mark_in_progress()
        except TaskAssignment.DoesNotExist:
            return Response(
                {'error': 'Task not assigned to this user'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Record workflow history
        WorkflowHistory.objects.create(
            task=task,
            changed_by=user,
            from_stage=TaskWorkflowState.ASSIGNED_TO_ANNOTATOR,
            to_stage=TaskWorkflowState.SUBMITTED_FOR_T1_REVIEW,
            transition_type='submission',
            metadata={'assignment_id': assignment.id}
        )
        
        return Response({
            'message': 'Task submitted for T1 review',
            'new_state': TaskWorkflowState.SUBMITTED_FOR_T1_REVIEW
        })
    
    def _approve_task(self, task, user, user_role, data):
        """Approve task at T1 or T2 review stage"""
        review_stage = data.get('review_stage')
        
        # Validate reviewer role
        if review_stage == 't1' and user_role.role not in [Role.TEAM_LEAD, Role.PROJECT_MANAGER, Role.ADMIN]:
            return Response(
                {'error': 'Only Team Leads or higher can approve at T1 stage'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if review_stage == 't2' and user_role.role not in [Role.PROJECT_MANAGER, Role.ADMIN]:
            return Response(
                {'error': 'Only Project Managers or Admins can approve at T2 stage'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Determine next state
        if review_stage == 't1':
            new_state = TaskWorkflowState.T1_APPROVED
        else:
            new_state = TaskWorkflowState.T2_APPROVED
        
        # Create review record
        TaskReview.objects.create(
            task=task,
            reviewer=user,
            review_stage=review_stage,
            action='approved'
        )
        
        # Record workflow history
        from_stage = TaskWorkflowState.SUBMITTED_FOR_T1_REVIEW if review_stage == 't1' else TaskWorkflowState.SUBMITTED_FOR_T2_REVIEW
        WorkflowHistory.objects.create(
            task=task,
            changed_by=user,
            from_stage=from_stage,
            to_stage=new_state,
            transition_type='approval',
            metadata={'review_stage': review_stage}
        )
        
        return Response({
            'message': f'Task approved at {review_stage.upper()} review',
            'new_state': new_state
        })
    
    def _reject_task(self, task, user, user_role, data):
        """Reject task with feedback"""
        review_stage = data.get('review_stage')
        feedback = data.get('feedback')
        feedback_data = data.get('feedback_data', {})
        
        # Validate reviewer role
        if review_stage == 't1' and user_role.role not in [Role.TEAM_LEAD, Role.PROJECT_MANAGER, Role.ADMIN]:
            return Response(
                {'error': 'Only Team Leads or higher can reject at T1 stage'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if review_stage == 't2' and user_role.role not in [Role.PROJECT_MANAGER, Role.ADMIN]:
            return Response(
                {'error': 'Only Project Managers or Admins can reject at T2 stage'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Create review record with feedback
        TaskReview.objects.create(
            task=task,
            reviewer=user,
            review_stage=review_stage,
            action='rejected',
            feedback=feedback,
            feedback_data=feedback_data
        )
        
        # Record workflow history
        from_stage = TaskWorkflowState.SUBMITTED_FOR_T1_REVIEW if review_stage == 't1' else TaskWorkflowState.SUBMITTED_FOR_T2_REVIEW
        WorkflowHistory.objects.create(
            task=task,
            changed_by=user,
            from_stage=from_stage,
            to_stage=TaskWorkflowState.T1_REJECTED if review_stage == 't1' else TaskWorkflowState.T2_REJECTED,
            transition_type='rejection',
            metadata={
                'review_stage': review_stage,
                'feedback': feedback,
                'feedback_data': feedback_data
            }
        )
        
        # Reassign to annotator
        self._reassign_to_annotator(task, user)
        
        return Response({
            'message': f'Task rejected at {review_stage.upper()} review and reassigned to annotator',
            'new_state': TaskWorkflowState.ASSIGNED_TO_ANNOTATOR
        })
    
    def _skip_review(self, task, user, user_role):
        """Skip T1 review (T2 only)"""
        if user_role.role not in [Role.PROJECT_MANAGER, Role.ADMIN]:
            return Response(
                {'error': 'Only Project Managers or Admins can skip review'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Create review record
        TaskReview.objects.create(
            task=task,
            reviewer=user,
            review_stage='t1',
            action='skipped'
        )
        
        # Record workflow history
        WorkflowHistory.objects.create(
            task=task,
            changed_by=user,
            from_stage=TaskWorkflowState.SUBMITTED_FOR_T1_REVIEW,
            to_stage=TaskWorkflowState.SUBMITTED_FOR_T2_REVIEW,
            transition_type='skip_review',
            metadata={'skipped_by': user.username}
        )
        
        return Response({
            'message': 'T1 review skipped, task submitted for T2 review',
            'new_state': TaskWorkflowState.SUBMITTED_FOR_T2_REVIEW
        })
    
    def _reassign_task(self, task, user, user_role, data):
        """Reassign task to another user"""
        if user_role.role not in [Role.PROJECT_MANAGER, Role.ADMIN]:
            return Response(
                {'error': 'Only Project Managers or Admins can reassign tasks'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        reassign_to_id = data.get('reassign_to')
        
        try:
            from django.contrib.auth import get_user_model
            User = get_user_model()
            new_assignee = User.objects.get(pk=reassign_to_id)
        except User.DoesNotExist:
            return Response(
                {'error': 'Target user not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Get target user's role
        try:
            target_user_role = UserRole.objects.get(user=new_assignee)
        except UserRole.DoesNotExist:
            return Response(
                {'error': 'Target user has no role assigned'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Mark current assignments as reassigned
        current_assignments = TaskAssignment.objects.filter(
            task=task,
            status__in=['pending', 'in_progress']
        )
        for assignment in current_assignments:
            assignment.mark_reassigned()
        
        # Create new assignment
        new_assignment = TaskAssignment.objects.create(
            task=task,
            assigned_to=new_assignee,
            assigned_by=user,
            project=task.project,
            assigned_role=target_user_role.role,
            status='pending'
        )
        
        # Record workflow history
        WorkflowHistory.objects.create(
            task=task,
            changed_by=user,
            to_stage=TaskWorkflowState.ASSIGNED_TO_ANNOTATOR,
            transition_type='reassignment',
            metadata={
                'from_user_id': user.id,
                'to_user_id': new_assignee.id,
                'assignment_id': new_assignment.id
            }
        )
        
        return Response({
            'message': f'Task reassigned to {new_assignee.username}',
            'new_state': TaskWorkflowState.ASSIGNED_TO_ANNOTATOR,
            'assignment_id': new_assignment.id
        })
    
    def _reassign_to_annotator(self, task, reviewer):
        """Helper to reassign task to original annotator after rejection"""
        try:
            # Find original annotator assignment
            original_assignment = TaskAssignment.objects.filter(
                task=task,
                status__in=['pending', 'in_progress', 'completed']
            ).order_by('assigned_at').first()
            
            if original_assignment and original_assignment.assigned_to:
                # Reassign to same annotator
                new_assignment = TaskAssignment.objects.create(
                    task=task,
                    assigned_to=original_assignment.assigned_to,
                    assigned_by=reviewer,
                    project=task.project,
                    assigned_role=original_assignment.assigned_role,
                    status='pending',
                    priority=original_assignment.priority + 10  # Higher priority for rework
                )
        except Exception as e:
            # Log error but don't fail the rejection
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f'Error reassigning task to annotator: {e}')


class TaskReviewViewSet(viewsets.ModelViewSet):
    """ViewSet for task reviews"""
    
    queryset = TaskReview.objects.all()
    serializer_class = TaskReviewSerializer
    filterset_fields = ['task', 'reviewer', 'review_stage', 'action']
    ordering_fields = ['created_at', 'review_stage']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return TaskReviewCreateSerializer
        return TaskReviewSerializer
    
    def perform_create(self, serializer):
        # Set reviewer to current user
        serializer.save(reviewer=self.request.user)
    
    @action(detail=False, methods=['get'])
    def my_reviews(self, request):
        """Get reviews performed by current user"""
        reviews = self.queryset.filter(reviewer=request.user)
        page = self.paginate_queryset(reviews)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_task(self, request):
        """Get reviews for a specific task"""
        task_id = request.query_params.get('task_id')
        if not task_id:
            return Response(
                {'error': 'task_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        reviews = self.queryset.filter(task_id=task_id)
        page = self.paginate_queryset(reviews)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)


class WorkflowHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for workflow history (read-only)"""
    
    queryset = WorkflowHistory.objects.all()
    serializer_class = WorkflowHistorySerializer
    filterset_fields = ['task', 'changed_by', 'to_stage', 'transition_type']
    ordering_fields = ['created_at']
    
    @action(detail=False, methods=['get'])
    def by_task(self, request):
        """Get workflow history for a specific task"""
        task_id = request.query_params.get('task_id')
        if not task_id:
            return Response(
                {'error': 'task_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        history = self.queryset.filter(task_id=task_id).order_by('-created_at')
        page = self.paginate_queryset(history)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)


class TaskAssignmentViewSet(viewsets.ModelViewSet):
    """ViewSet for task assignments"""
    
    queryset = TaskAssignment.objects.all()
    serializer_class = TaskAssignmentSerializer
    filterset_fields = ['task', 'assigned_to', 'project', 'status']
    ordering_fields = ['priority', 'assigned_at', 'due_date']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return TaskAssignmentCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return TaskAssignmentUpdateSerializer
        return TaskAssignmentSerializer
    
    def perform_create(self, serializer):
        # Set assigned_by to current user if not provided
        if not serializer.validated_data.get('assigned_by'):
            serializer.save(assigned_by=self.request.user)
        else:
            serializer.save()
    
    @action(detail=False, methods=['get'])
    def my_queue(self, request):
        """Get current user's task queue"""
        user = request.user
        assignments = self.queryset.filter(
            assigned_to=user,
            status__in=['pending', 'in_progress']
        ).order_by('priority', '-assigned_at')
        
        # Serialize as task queue format
        queue_items = []
        for assignment in assignments:
            queue_items.append({
                'task_id': assignment.task.id,
                'task_data': assignment.task.data if hasattr(assignment.task, 'data') else {},
                'assignment_id': assignment.id,
                'status': assignment.status,
                'priority': assignment.priority,
                'assigned_at': assignment.assigned_at,
                'due_date': assignment.due_date
            })
        
        page = self.paginate_queryset(queue_items)
        serializer = TaskQueueSerializer(page, many=True)
        return self.get_paginated_response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_project(self, request):
        """Get task assignments for a project"""
        project_id = request.query_params.get('project_id')
        if not project_id:
            return Response(
                {'error': 'project_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        assignments = self.queryset.filter(project_id=project_id)
        page = self.paginate_queryset(assignments)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def bulk_assign(self, request):
        """Bulk assign tasks to a user"""
        serializer = BulkTaskAssignmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        task_ids = serializer.validated_data['task_ids']
        assigned_to_id = serializer.validated_data['assigned_to']
        priority = serializer.validated_data.get('priority', 0)
        due_date = serializer.validated_data.get('due_date')
        
        # Get target user
        from django.contrib.auth import get_user_model
        User = get_user_model()
        try:
            assigned_to = User.objects.get(pk=assigned_to_id)
        except User.DoesNotExist:
            return Response(
                {'error': 'Target user not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Get user role
        try:
            user_role = UserRole.objects.get(user=assigned_to)
        except UserRole.DoesNotExist:
            return Response(
                {'error': 'Target user has no role assigned'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get project (from first task)
        try:
            from tasks.models import Task
            first_task = Task.objects.get(pk=task_ids[0])
            project = first_task.project
        except Task.DoesNotExist:
            return Response(
                {'error': 'Task not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Create assignments
        with transaction.atomic():
            assignments_created = []
            for task_id in task_ids:
                try:
                    assignment = TaskAssignment.objects.create(
                        task_id=task_id,
                        assigned_to=assigned_to,
                        assigned_by=request.user,
                        project=project,
                        assigned_role=user_role.role,
                        priority=priority,
                        due_date=due_date,
                        status='pending'
                    )
                    assignments_created.append(assignment.id)
                except Exception as e:
                    # Log but continue with other tasks
                    import logging
                    logger = logging.getLogger(__name__)
                    logger.error(f'Error creating assignment for task {task_id}: {e}')
        
        return Response({
            'message': f'Created {len(assignments_created)} assignments',
            'assignment_ids': assignments_created
        })
    
    @action(detail=True, methods=['post'])
    def mark_complete(self, request, pk=None):
        """Mark assignment as complete"""
        try:
            assignment = self.get_object()
            assignment.mark_complete()
            return Response({
                'message': 'Assignment marked as complete',
                'assignment_id': assignment.id
            })
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=True, methods=['post'])
    def mark_in_progress(self, request, pk=None):
        """Mark assignment as in progress"""
        try:
            assignment = self.get_object()
            assignment.mark_in_progress()
            return Response({
                'message': 'Assignment marked as in progress',
                'assignment_id': assignment.id
            })
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )