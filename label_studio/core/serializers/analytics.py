"""
Serializers for analytics models

Handles serialization for metrics and dashboards.
"""

from rest_framework import serializers

from core.models import UserPerformanceMetrics, ProjectMetrics, SystemMetrics, SkillPerformance, ActivityLog


class UserPerformanceMetricsSerializer(serializers.ModelSerializer):
    """Serializer for user performance metrics"""
    
    username = serializers.CharField(source='user.username', read_only=True)
    project_title = serializers.CharField(source='project.title', read_only=True)
    avg_annotation_time_minutes = serializers.ReadOnlyField()
    avg_review_time_minutes = serializers.ReadOnlyField()
    rework_rate_percentage = serializers.ReadOnlyField()
    acceptance_rate_percentage = serializers.SerializerMethodField()
    
    class Meta:
        model = UserPerformanceMetrics
        fields = [
            'id',
            'user',
            'username',
            'project',
            'project_title',
            'tasks_completed',
            'tasks_submitted',
            'tasks_rejected',
            'tasks_reworked',
            'total_annotation_time',
            'total_review_time',
            'acceptance_rate',
            'avg_rejection_rate',
            'reviews_performed',
            'reviews_approved',
            'reviews_rejected',
            'avg_annotation_time_minutes',
            'avg_review_time_minutes',
            'rework_rate_percentage',
            'calculated_at',
            'period_start',
            'period_end',
        ]
    
    def get_acceptance_rate_percentage(self, obj):
        """Get acceptance rate as percentage"""
        return float(obj.acceptance_rate)


class ProjectMetricsSerializer(serializers.ModelSerializer):
    """Serializer for project metrics"""
    
    project_title = serializers.CharField(source='project.title', read_only=True)
    completion_rate_percentage = serializers.SerializerMethodField()
    quality_score_percentage = serializers.SerializerMethodField()
    
    class Meta:
        model = ProjectMetrics
        fields = [
            'id',
            'project',
            'project_title',
            'total_tasks',
            'completed_tasks',
            'pending_tasks',
            'overall_acceptance_rate',
            't1_acceptance_rate',
            't2_acceptance_rate',
            'tasks_per_day',
            'avg_turnaround_time',
            'total_annotators',
            'total_team_leads',
            'active_assignments',
            'total_hours_spent',
            'total_cost',
            'completion_rate_percentage',
            'quality_score_percentage',
            'calculated_at',
            'period_start',
            'period_end',
        ]
    
    def get_completion_rate_percentage(self, obj):
        """Get completion rate as percentage"""
        if obj.total_tasks == 0:
            return 0.0
        return round((obj.completed_tasks / obj.total_tasks) * 100, 2)
    
    def get_quality_score_percentage(self, obj):
        """Get quality score as percentage"""
        return float(obj.overall_acceptance_rate)


class SystemMetricsSerializer(serializers.ModelSerializer):
    """Serializer for system-wide metrics"""
    
    active_users_percentage_24h = serializers.SerializerMethodField()
    active_projects_percentage = serializers.SerializerMethodField()
    completion_rate_percentage = serializers.SerializerMethodField()
    
    class Meta:
        model = SystemMetrics
        fields = [
            'id',
            'total_users',
            'active_users_24h',
            'active_users_7d',
            'total_projects',
            'active_projects',
            'total_tasks',
            'completed_tasks',
            'in_progress_tasks',
            'overall_quality_score',
            'avg_acceptance_rate',
            'annotations_last_24h',
            'reviews_last_24h',
            'assignments_last_24h',
            'total_cost',
            'estimated_revenue',
            'active_users_percentage_24h',
            'active_projects_percentage',
            'completion_rate_percentage',
            'calculated_at',
            'period_start',
            'period_end',
        ]
    
    def get_active_users_percentage_24h(self, obj):
        """Get active users percentage"""
        if obj.total_users == 0:
            return 0.0
        return round((obj.active_users_24h / obj.total_users) * 100, 2)
    
    def get_active_projects_percentage(self, obj):
        """Get active projects percentage"""
        if obj.total_projects == 0:
            return 0.0
        return round((obj.active_projects / obj.total_projects) * 100, 2)
    
    def get_completion_rate_percentage(self, obj):
        """Get completion rate"""
        if obj.total_tasks == 0:
            return 0.0
        return round((obj.completed_tasks / obj.total_tasks) * 100, 2)


class SkillPerformanceSerializer(serializers.ModelSerializer):
    """Serializer for skill performance metrics"""
    
    username = serializers.CharField(source='user.username', read_only=True)
    quality_score_percentage = serializers.SerializerMethodField()
    
    class Meta:
        model = SkillPerformance
        fields = [
            'id',
            'user',
            'username',
            'skill_name',
            'tasks_completed',
            'acceptance_rate',
            'avg_time_per_task',
            'quality_score',
            'quality_score_percentage',
            'calculated_at',
        ]
    
    def get_quality_score_percentage(self, obj):
        """Get quality score as percentage"""
        return float(obj.quality_score)


class ActivityLogSerializer(serializers.ModelSerializer):
    """Serializer for activity logs"""
    
    username = serializers.CharField(source='user.username', read_only=True)
    action_display = serializers.CharField(source='get_action_type_display', read_only=True)
    
    class Meta:
        model = ActivityLog
        fields = [
            'id',
            'user',
            'username',
            'project',
            'action_type',
            'action_display',
            'metadata',
            'created_at',
        ]


class AnnotatorDashboardSerializer(serializers.Serializer):
    """Serializer for annotator dashboard"""
    
    # Task metrics
    tasks_completed = serializers.IntegerField(read_only=True)
    tasks_in_queue = serializers.IntegerField(read_only=True)
    tasks_submitted = serializers.IntegerField(read_only=True)
    
    # Performance metrics
    acceptance_rate = serializers.DecimalField(max_digits=5, decimal_places=2, read_only=True)
    avg_time_per_task = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    
    # Feedback summary
    recent_feedback = serializers.ListField(child=serializers.DictField(), read_only=True)
    skills_to_improve = serializers.ListField(child=serializers.CharField(), read_only=True)


class TeamLeadDashboardSerializer(serializers.Serializer):
    """Serializer for team lead dashboard"""
    
    # Annotator performance (top performers)
    top_annotators = serializers.ListField(
        child=serializers.DictField(),
        read_only=True
    )
    
    # Review queue
    pending_reviews = serializers.IntegerField(read_only=True)
    avg_review_time = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    
    # Rejection rate
    rejection_rate = serializers.DecimalField(max_digits=5, decimal_places=2, read_only=True)
    tasks_rejected = serializers.IntegerField(read_only=True)


class ProjectManagerDashboardSerializer(serializers.Serializer):
    """Serializer for project manager dashboard"""
    
    # Project metrics
    total_tasks = serializers.IntegerField(read_only=True)
    completed_tasks = serializers.IntegerField(read_only=True)
    tasks_in_progress = serializers.IntegerField(read_only=True)
    completion_rate = serializers.DecimalField(max_digits=5, decimal_places=2, read_only=True)
    
    # Team performance
    team_performance = serializers.ListField(
        child=serializers.DictField(),
        read_only=True
    )
    
    # Quality metrics
    t1_acceptance_rate = serializers.DecimalField(max_digits=5, decimal_places=2, read_only=True)
    t2_acceptance_rate = serializers.DecimalField(max_digits=5, decimal_places=2, read_only=True)
    rework_count = serializers.IntegerField(read_only=True)
    
    # Velocity metrics
    tasks_per_day = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    avg_turnaround_time = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    
    # Cost tracking
    total_hours = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    total_cost = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)


class AdminDashboardSerializer(serializers.Serializer):
    """Serializer for admin dashboard"""
    
    # Platform metrics
    total_users = serializers.IntegerField(read_only=True)
    active_users = serializers.IntegerField(read_only=True)
    total_projects = serializers.IntegerField(read_only=True)
    active_projects = serializers.IntegerField(read_only=True)
    
    # Task metrics
    total_tasks = serializers.IntegerField(read_only=True)
    completed_tasks = serializers.IntegerField(read_only=True)
    overall_quality_score = serializers.DecimalField(max_digits=5, decimal_places=2, read_only=True)
    
    # Activity metrics
    annotations_24h = serializers.IntegerField(read_only=True)
    reviews_24h = serializers.IntegerField(read_only=True)
    assignments_24h = serializers.IntegerField(read_only=True)
    
    # Financial metrics
    total_cost = serializers.DecimalField(max_digits=14, decimal_places=2, read_only=True)
    estimated_revenue = serializers.DecimalField(max_digits=14, decimal_places=2, read_only=True)
    
    # Top projects
    top_projects = serializers.ListField(
        child=serializers.DictField(),
        read_only=True
    )