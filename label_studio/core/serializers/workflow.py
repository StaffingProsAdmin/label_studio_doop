"""
Serializers for workflow models

Handles serialization for task reviews, workflow history,
and task assignments.
"""

from rest_framework import serializers

from core.models import TaskReview, WorkflowHistory, TaskAssignment, TaskWorkflowState, Role


class TaskReviewSerializer(serializers.ModelSerializer):
    """Serializer for task reviews"""
    
    reviewer_username = serializers.CharField(source='reviewer.username', read_only=True)
    task_id = serializers.IntegerField(source='task.id', read_only=True)
    action_display = serializers.CharField(source='get_action_display', read_only=True)
    review_stage_display = serializers.CharField(source='get_review_stage_display', read_only=True)
    
    class Meta:
        model = TaskReview
        fields = [
            'id',
            'task',
            'task_id',
            'reviewer',
            'reviewer_username',
            'annotation',
            'action',
            'action_display',
            'review_stage',
            'review_stage_display',
            'feedback',
            'feedback_data',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate(self, data):
        """Validate review data"""
        action = data.get('action')
        review_stage = data.get('review_stage')
        
        # Validate action and review stage combination
        if review_stage == 't1' and action == 'skipped':
            raise serializers.ValidationError({
                'action': 'T1 reviews cannot be skipped. Only T2 reviews can be skipped.'
            })
        
        return data


class TaskReviewCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating task reviews"""
    
    class Meta:
        model = TaskReview
        fields = [
            'task',
            'annotation',
            'action',
            'review_stage',
            'feedback',
            'feedback_data',
        ]


class WorkflowHistorySerializer(serializers.ModelSerializer):
    """Serializer for workflow history"""
    
    changed_by_username = serializers.CharField(source='changed_by.username', read_only=True)
    task_id = serializers.IntegerField(source='task.id', read_only=True)
    
    class Meta:
        model = WorkflowHistory
        fields = [
            'id',
            'task',
            'task_id',
            'changed_by',
            'changed_by_username',
            'annotation',
            'from_stage',
            'to_stage',
            'transition_type',
            'metadata',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class TaskAssignmentSerializer(serializers.ModelSerializer):
    """Serializer for task assignments"""
    
    assigned_to_username = serializers.CharField(source='assigned_to.username', read_only=True)
    assigned_by_username = serializers.CharField(source='assigned_by.username', read_only=True)
    task_id = serializers.IntegerField(source='task.id', read_only=True)
    project_id = serializers.IntegerField(source='project.id', read_only=True)
    role_display = serializers.CharField(source='get_assigned_role_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = TaskAssignment
        fields = [
            'id',
            'task',
            'task_id',
            'assigned_to',
            'assigned_to_username',
            'assigned_by',
            'assigned_by_username',
            'project',
            'project_id',
            'assigned_role',
            'role_display',
            'status',
            'status_display',
            'priority',
            'due_date',
            'assigned_at',
            'completed_at',
            'reassigned_at',
        ]
        read_only_fields = [
            'id',
            'assigned_at',
            'completed_at',
            'reassigned_at',
        ]


class TaskAssignmentCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating task assignments"""
    
    class Meta:
        model = TaskAssignment
        fields = [
            'task',
            'assigned_to',
            'assigned_by',
            'project',
            'assigned_role',
            'priority',
            'due_date',
        ]
    
    def validate(self, data):
        """Validate assignment data"""
        task = data.get('task')
        assigned_to = data.get('assigned_to')
        
        # Check if task is already assigned to same user
        existing = TaskAssignment.objects.filter(
            task=task,
            assigned_to=assigned_to,
            status__in=['pending', 'in_progress']
        ).exists()
        
        if existing:
            raise serializers.ValidationError({
                'task': f'Task is already assigned to this user.'
            })
        
        return data


class TaskAssignmentUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating task assignments"""
    
    class Meta:
        model = TaskAssignment
        fields = [
            'status',
            'priority',
            'due_date',
        ]


class TaskWorkflowTransitionSerializer(serializers.Serializer):
    """Serializer for task workflow state transitions"""
    
    action = serializers.ChoiceField(choices=['submit', 'approve', 'reject', 'skip_review', 'reassign'])
    review_stage = serializers.ChoiceField(choices=['t1', 't2'], required=False)
    feedback = serializers.CharField(required=False, allow_blank=True)
    feedback_data = serializers.JSONField(required=False, default=dict)
    reassign_to = serializers.IntegerField(required=False, help_text='User ID to reassign task to')
    
    def validate(self, data):
        """Validate transition data"""
        action = data.get('action')
        
        # Validate required fields based on action
        if action == 'reject' and not data.get('feedback'):
            raise serializers.ValidationError({
                'feedback': 'Feedback is required when rejecting a task.'
            })
        
        if action == 'reassign' and not data.get('reassign_to'):
            raise serializers.ValidationError({
                'reassign_to': 'reassign_to is required when reassigning a task.'
            })
        
        if action in ['approve', 'reject', 'skip_review'] and not data.get('review_stage'):
            raise serializers.ValidationError({
                'review_stage': 'review_stage is required for this action.'
            })
        
        return data


class BulkTaskAssignmentSerializer(serializers.Serializer):
    """Serializer for bulk task assignment"""
    
    task_ids = serializers.ListField(
        child=serializers.IntegerField(),
        help_text='List of task IDs to assign'
    )
    assigned_to = serializers.IntegerField(help_text='User ID to assign tasks to')
    priority = serializers.IntegerField(default=0, required=False)
    due_date = serializers.DateTimeField(required=False)
    
    def validate_task_ids(self, value):
        """Validate task IDs list"""
        if not value:
            raise serializers.ValidationError('task_ids cannot be empty.')
        if len(value) > 100:
            raise serializers.ValidationError('Cannot assign more than 100 tasks at once.')
        return value


class TaskQueueSerializer(serializers.Serializer):
    """Serializer for task queue responses"""
    
    task_id = serializers.IntegerField()
    task_data = serializers.JSONField()
    assignment_id = serializers.IntegerField()
    status = serializers.CharField()
    priority = serializers.IntegerField()
    assigned_at = serializers.DateTimeField()
    due_date = serializers.DateTimeField(required=False)
    reviewer_name = serializers.CharField(required=False)