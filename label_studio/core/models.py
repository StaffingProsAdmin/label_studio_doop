"""
Core models for Label Studio
"""

import json
import logging

from django.conf import settings
from django.db import models
from django.db.models import JSONField
from django.utils.translation import gettext_lazy as _
from django.core import serializers
from django.utils import timezone

logger = logging.getLogger(__name__)


# ==============================================================================
# ORIGINAL LABEL STUDIO MODELS
# ==============================================================================

class AsyncMigrationStatus(models.Model):
    class Meta:
        app_label = 'core'
        
    meta = JSONField(
        'meta',
        null=True,
        default=dict,
        help_text='Meta is for any params for migrations, e.g.: project, filter or error message.',
    )

    project = models.ForeignKey(
        'projects.Project',
        related_name='asyncmigrationstatus',
        on_delete=models.CASCADE,
        null=True,
        help_text='Project ID for this migration',
    )

    name = models.TextField('migration_name', help_text='Migration name')

    STATUS_SCHEDULED = 'SCHEDULED'
    STATUS_STARTED = 'STARTED'
    STATUS_IN_PROGRESS = 'IN PROGRESS'
    STATUS_FINISHED = 'FINISHED'
    STATUS_ERROR = 'ERROR'
    STATUS_CHOICES = (
        (STATUS_SCHEDULED, 'Migration is scheduled but not yet started.'),
        (STATUS_STARTED, 'Migration is started or queued.'),
        (STATUS_IN_PROGRESS, 'Migration is in progress. Check meta for job_id or status.'),
        (STATUS_FINISHED, 'Migration completed successfully.'),
        (STATUS_ERROR, 'Migration completed with errors. Check meta for more info.'),
    )
    status = models.CharField(max_length=100, choices=STATUS_CHOICES, null=True, default=None)

    created_at = models.DateTimeField(_('created at'), auto_now_add=True, help_text='Creation time')
    updated_at = models.DateTimeField(_('updated at'), auto_now=True, help_text='Last updated time')

    def __str__(self):
        return f'(id={self.id}) ' + self.name + (' at project ' + str(self.project) if self.project else '')


class DeletedRow(models.Model):
    """
    Model to store deleted rows of other models.
    Useful for using as backup for deleted rows, in case we need to restore them.
    """
    
    class Meta:
        app_label = 'core'

    model = models.CharField(max_length=1024)   # tasks.task, projects.project, etc.
    row_id = models.IntegerField(null=True)   # primary key of deleted row. task.id, project.id, etc.
    data = JSONField(null=True, blank=True)   # serialized json of deleted row.
    reason = models.TextField(null=True, blank=True)   # reason for deletion.
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # optional fields for searching purposes
    organization_id = models.IntegerField(null=True, blank=True)
    project_id = models.IntegerField(null=True, blank=True)
    user_id = models.IntegerField(null=True, blank=True)

    @classmethod
    def serialize_and_create(cls, model, **kwargs) -> 'DeletedRow':
        data = json.loads(serializers.serialize('json', [model]))[0]
        model = data['model']
        row_id = int(data['pk'])
        return cls.objects.create(model=model, row_id=row_id, data=data, **kwargs)

    @classmethod
    def bulk_serialize_and_create(cls, queryset, **kwargs) -> list['DeletedRow']:
        serialized_data = json.loads(serializers.serialize('json', queryset))
        bulk_objects = []
        for data in serialized_data:
            model = data['model']
            row_id = int(data['pk'])
            bulk_objects.append(cls(model=model, row_id=row_id, data=data, **kwargs))
        return cls.objects.bulk_create(bulk_objects)


# ==============================================================================
# RBAC (ROLE-BASED ACCESS CONTROL) MODELS
# ==============================================================================

class Role(models.TextChoices):
    """Role hierarchy for RBAC system"""
    ADMIN = 'admin', _('Admin')
    PROJECT_MANAGER = 'project_manager', _('Project Manager (T2 Reviewer)')
    TEAM_LEAD = 'team_lead', _('Team Lead (T1 Reviewer)')
    ANNOTATOR = 'annotator', _('Annotator')


class UserRole(models.Model):
    """
    Extends User model with RBAC role and additional attributes.
    
    This model stores the base role for a user across the platform,
    along with skills, pay rate, and other metadata.
    """
    
    ROLE_HIERARCHY = {
        Role.ADMIN.value: 4,
        Role.PROJECT_MANAGER.value: 3,
        Role.TEAM_LEAD.value: 2,
        Role.ANNOTATOR.value: 1,
    }
    
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='rbac_role'
    )
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.ANNOTATOR,
        help_text='Base role for user across the platform'
    )
    skills = models.JSONField(
        default=list,
        help_text='List of skills (e.g., ["LiDAR", "3D Annotation", "Tracking"])'
    )
    pay_rate = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text='Hourly or fixed pay rate'
    )
    rate_type = models.CharField(
        max_length=20,
        choices=[('hourly', 'Hourly'), ('fixed', 'Fixed Rate')],
        default='hourly',
        help_text='Type of pay rate'
    )
    availability = models.CharField(
        max_length=20,
        choices=[
            ('full-time', 'Full-time'),
            ('part-time', 'Part-time'),
            ('freelance', 'Freelance'),
        ],
        default='full-time',
        help_text='User availability status'
    )
    phone = models.CharField(max_length=20, null=True, blank=True)
    location = models.CharField(max_length=100, null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'user_role'
        app_label = 'core'
        verbose_name = _('User Role')
        verbose_name_plural = _('User Roles')
        indexes = [
            models.Index(fields=['role']),
            models.Index(fields=['skills']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.role}"
    
    def can_assign_role(self, target_role):
        """
        Check if user can assign target role.
        
        Users can assign roles that are equal to or lower in the hierarchy.
        Admins can assign any role.
        
        Args:
            target_role: string value of role (e.g., 'admin', 'annotator')
        """
        user_level = self.ROLE_HIERARCHY.get(self.role, 0)
        target_value = target_role.value if hasattr(target_role, 'value') else target_role
        target_level = self.ROLE_HIERARCHY.get(target_value, 0)
        return user_level >= target_level
    
    def can_manage_project(self):
        """Check if user can manage projects"""
        return self.role in [Role.ADMIN.value, Role.PROJECT_MANAGER.value]
    
    def can_review_t1(self):
        """Check if user can perform T1 reviews"""
        return self.role in [Role.ADMIN.value, Role.PROJECT_MANAGER.value, Role.TEAM_LEAD.value]
    
    def can_review_t2(self):
        """Check if user can perform T2 reviews"""
        return self.role in [Role.ADMIN.value, Role.PROJECT_MANAGER.value]


class ProjectMembership(models.Model):
    """
    Track user's role within a specific project.
    
    This allows users to have different roles in different projects.
    If no membership exists, the user's base role is used.
    """
    
    project = models.ForeignKey(
        'projects.Project',
        on_delete=models.CASCADE,
        related_name='memberships'
    )
    user_role = models.ForeignKey(
        'core.UserRole',
        on_delete=models.CASCADE,
        related_name='project_memberships'
    )
    role_in_project = models.CharField(
        max_length=20,
        choices=Role.choices,
        help_text='Override role for this specific project'
    )
    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='added_memberships',
        help_text='Who added this user to the project'
    )
    added_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'project_membership'
        app_label = 'core'
        verbose_name = _('Project Membership')
        verbose_name_plural = _('Project Memberships')
        unique_together = [['project', 'user_role']]
        indexes = [
            models.Index(fields=['project', 'is_active']),
            models.Index(fields=['role_in_project']),
        ]
    
    def __str__(self):
        return f"{self.user_role.user.username} in {self.project.title} - {self.role_in_project}"


class FreePool(models.Model):
    """
    Track users available for assignment to new projects.
    
    This model maintains a denormalized view of available users
    for quick filtering by skills, role, and availability.
    """
    
    user_role = models.OneToOneField(
        'core.UserRole',
        on_delete=models.CASCADE,
        related_name='free_pool'
    )
    is_available = models.BooleanField(
        default=True,
        help_text='Whether user is available for new project assignments'
    )
    current_project_ids = models.JSONField(
        default=list,
        help_text='List of project IDs user is currently assigned to'
    )
    skills = models.JSONField(
        default=list,
        help_text='Denormalized skills for quick filtering'
    )
    pay_rate = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text='Denormalized pay rate for quick filtering'
    )
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'free_pool'
        app_label = 'core'
        verbose_name = _('Free Pool User')
        verbose_name_plural = _('Free Pool Users')
        indexes = [
            models.Index(fields=['is_available']),
            models.Index(fields=['skills']),
        ]
    
    def __str__(self):
        availability = "Available" if self.is_available else "Unavailable"
        return f"{self.user_role.user.username} - {availability}"
    
    @classmethod
    def get_available_by_skills(cls, skills):
        """
        Get available users who have ALL specified skills.
        
        Args:
            skills: List of skill strings (e.g., ['LiDAR', '3D Annotation'])
        
        Returns:
            QuerySet of FreePool entries
        """
        queryset = cls.objects.filter(is_available=True)
        
        for skill in skills:
            queryset = queryset.filter(skills__contains=skill)
        
        return queryset


# ==============================================================================
# WORKFLOW MODELS
# ==============================================================================

class TaskWorkflowState(models.TextChoices):
    """
    Task workflow states for the hierarchical review process.
    
    Flow:
    ASSIGNED_TO_ANNOTATOR → SUBMITTED_FOR_T1_REVIEW
    SUBMITTED_FOR_T1_REVIEW → T1_APPROVED | T1_REJECTED
    T1_APPROVED → SUBMITTED_FOR_T2_REVIEW
    SUBMITTED_FOR_T2_REVIEW → T2_APPROVED | T2_REJECTED | T2_SKIPPED_REVIEW
    
    Rejections return to:
    - T1_REJECTED → ASSIGNED_TO_ANNOTATOR (with feedback)
    - T2_REJECTED → ASSIGNED_TO_ANNOTATOR or SUBMITTED_FOR_T1_REVIEW
    """
    ASSIGNED_TO_ANNOTATOR = 'assigned_to_annotator', _('Assigned to Annotator')
    SUBMITTED_FOR_T1_REVIEW = 'submitted_for_t1_review', _('Submitted for T1 Review')
    T1_APPROVED = 't1_approved', _('T1 Approved')
    T1_REJECTED = 't1_rejected', _('T1 Rejected')
    SUBMITTED_FOR_T2_REVIEW = 'submitted_for_t2_review', _('Submitted for T2 Review')
    T2_APPROVED = 't2_approved', _('T2 Approved')
    T2_REJECTED = 't2_rejected', _('T2 Rejected')
    T2_SKIPPED_REVIEW = 't2_skipped_review', _('T2 Skipped Review')


class TaskReview(models.Model):
    """
    Track task reviews performed by Team Leads and Project Managers.
    
    Each review records who reviewed, when, what action was taken,
    and any feedback provided.
    """
    
    ACTION_CHOICES = [
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('skipped', 'Skipped'),
    ]
    
    REVIEW_STAGE_CHOICES = [
        ('t1', 'T1 Review (Team Lead)'),
        ('t2', 'T2 Review (Project Manager)'),
    ]
    
    task = models.ForeignKey(
        'tasks.Task',
        on_delete=models.CASCADE,
        related_name='reviews',
        help_text='The task being reviewed'
    )
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='task_reviews',
        help_text='The user who performed the review'
    )
    annotation = models.ForeignKey(
        'tasks.Annotation',
        on_delete=models.SET_NULL,
        null=True,
        related_name='reviews',
        help_text='The annotation being reviewed'
    )
    
    action = models.CharField(
        max_length=20,
        choices=ACTION_CHOICES,
        help_text='Action taken during review'
    )
    review_stage = models.CharField(
        max_length=20,
        choices=REVIEW_STAGE_CHOICES,
        help_text='Stage at which review was performed'
    )
    feedback = models.TextField(
        blank=True,
        help_text='Feedback provided to annotator'
    )
    feedback_data = models.JSONField(
        default=dict,
        help_text='Structured feedback data (e.g., issue categories, severity)'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'task_review'
        app_label = 'core'
        verbose_name = _('Task Review')
        verbose_name_plural = _('Task Reviews')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['task']),
            models.Index(fields=['reviewer']),
            models.Index(fields=['review_stage']),
            models.Index(fields=['action']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        action_text = self.get_action_display()
        stage_text = self.get_review_stage_display()
        reviewer_name = self.reviewer.username if self.reviewer else 'Unknown'
        return f"{self.task.id} - {stage_text} - {action_text} by {reviewer_name}"


class WorkflowHistory(models.Model):
    """
    Track all state transitions for tasks.
    
    This provides a complete audit trail of how tasks moved
    through the workflow, including who made changes and when.
    """
    
    task = models.ForeignKey(
        'tasks.Task',
        on_delete=models.CASCADE,
        related_name='workflow_history',
        help_text='The task that changed state'
    )
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='workflow_changes',
        help_text='User who triggered the state change'
    )
    annotation = models.ForeignKey(
        'tasks.Annotation',
        on_delete=models.SET_NULL,
        null=True,
        related_name='workflow_history',
        help_text='Annotation associated with state change'
    )
    
    from_stage = models.CharField(
        max_length=50,
        blank=True,
        help_text='Previous workflow state'
    )
    to_stage = models.CharField(
        max_length=50,
        help_text='New workflow state'
    )
    transition_type = models.CharField(
        max_length=50,
        help_text='Type of transition (e.g., submission, approval, rejection, assignment)'
    )
    metadata = models.JSONField(
        default=dict,
        help_text='Additional metadata about the transition'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'workflow_history'
        app_label = 'core'
        verbose_name = _('Workflow History')
        verbose_name_plural = _('Workflow Histories')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['task']),
            models.Index(fields=['changed_by']),
            models.Index(fields=['to_stage']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return f"Task {self.task.id}: {self.from_stage} → {self.to_stage} by {self.changed_by.username if self.changed_by else 'Unknown'}"


class TaskAssignment(models.Model):
    """
    Track task assignments to users.
    
    This model manages the assignment queue and allows
    reassignment and bulk assignment operations.
    """
    
    task = models.ForeignKey(
        'tasks.Task',
        on_delete=models.CASCADE,
        related_name='assignments',
        help_text='The task being assigned'
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='assigned_tasks',
        help_text='User the task is assigned to'
    )
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='assigned_tasks_by',
        help_text='User who made the assignment'
    )
    project = models.ForeignKey(
        'projects.Project',
        on_delete=models.CASCADE,
        related_name='task_assignments',
        help_text='Project the task belongs to'
    )
    
    assigned_role = models.CharField(
        max_length=20,
        choices=Role.choices,
        help_text='Role of user at time of assignment'
    )
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('in_progress', 'In Progress'),
            ('completed', 'Completed'),
            ('reassigned', 'Reassigned'),
        ],
        default='pending',
        help_text='Status of the assignment'
    )
    priority = models.IntegerField(
        default=0,
        help_text='Priority for ordering (higher = more urgent)'
    )
    due_date = models.DateTimeField(
        null=True,
        blank=True,
        help_text='Deadline for task completion'
    )
    
    assigned_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    reassigned_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'task_assignment'
        app_label = 'core'
        verbose_name = _('Task Assignment')
        verbose_name_plural = _('Task Assignments')
        ordering = ['priority', '-assigned_at']
        indexes = [
            models.Index(fields=['task']),
            models.Index(fields=['assigned_to']),
            models.Index(fields=['project']),
            models.Index(fields=['status']),
            models.Index(fields=['priority', '-assigned_at']),
            models.Index(fields=['assigned_to', 'status', 'priority']),
        ]
    
    def __str__(self):
        return f"Task {self.task.id} assigned to {self.assigned_to.username} ({self.status})"
    
    def mark_completed(self):
        """Mark assignment as completed"""
        self.status = 'completed'
        self.completed_at = timezone.now()
        self.save()
    
    def mark_reassigned(self):
        """Mark assignment as reassigned"""
        self.status = 'reassigned'
        self.reassigned_at = timezone.now()
        self.save()
    
    def mark_in_progress(self):
        """Mark assignment as in progress"""
        self.status = 'in_progress'
        self.save()


# ==============================================================================
# ANALYTICS MODELS
# ==============================================================================

class UserPerformanceMetrics(models.Model):
    """
    Track performance metrics for individual users.
    
    Updated periodically or on task completion to provide
    real-time analytics for dashboards.
    """
    
    user = models.OneToOneField(
        'users.User',
        on_delete=models.CASCADE,
        related_name='performance_metrics',
        help_text='User these metrics belong to'
    )
    project = models.ForeignKey(
        'projects.Project',
        on_delete=models.CASCADE,
        related_name='user_performance_metrics',
        help_text='Project context for metrics'
    )
    
    tasks_completed = models.IntegerField(default=0, help_text='Total tasks completed by user')
    tasks_submitted = models.IntegerField(default=0, help_text='Total tasks submitted for review')
    tasks_rejected = models.IntegerField(default=0, help_text='Total tasks rejected (returned for rework)')
    tasks_reworked = models.IntegerField(default=0, help_text='Total tasks that went through rework')
    
    total_annotation_time = models.IntegerField(default=0, help_text='Total time spent annotating (seconds)')
    total_review_time = models.IntegerField(default=0, help_text='Total time spent reviewing (seconds)')
    
    acceptance_rate = models.DecimalField(
        max_digits=5, decimal_places=2, default=100.0,
        help_text='Percentage of tasks accepted on first submission'
    )
    avg_rejection_rate = models.DecimalField(
        max_digits=5, decimal_places=2, default=0.0,
        help_text='Percentage of tasks rejected'
    )
    
    reviews_performed = models.IntegerField(default=0, help_text='Total reviews performed by user')
    reviews_approved = models.IntegerField(default=0, help_text='Tasks approved by reviewer')
    reviews_rejected = models.IntegerField(default=0, help_text='Tasks rejected by reviewer')
    
    calculated_at = models.DateTimeField(auto_now=True)
    period_start = models.DateTimeField(help_text='Start date of metrics period')
    period_end = models.DateTimeField(help_text='End date of metrics period')
    
    class Meta:
        db_table = 'user_performance_metrics'
        app_label = 'core'
        verbose_name = _('User Performance Metrics')
        verbose_name_plural = _('User Performance Metrics')
        ordering = ['-calculated_at']
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['project']),
            models.Index(fields=['-calculated_at']),
            models.Index(fields=['project', 'user']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.project.title} ({self.calculated_at.date()})"
    
    @property
    def avg_annotation_time(self):
        """Average time per annotation in minutes"""
        if self.tasks_completed == 0:
            return 0
        return round(self.total_annotation_time / max(self.tasks_completed, 1) / 60, 2)
    
    @property
    def avg_review_time(self):
        """Average time per review in minutes"""
        if self.reviews_performed == 0:
            return 0
        return round(self.total_review_time / max(self.reviews_performed, 1) / 60, 2)
    
    @property
    def rework_rate(self):
        """Percentage of tasks requiring rework"""
        if self.tasks_completed == 0:
            return 0.0
        return round((self.tasks_reworked / self.tasks_completed) * 100, 2)


class ProjectMetrics(models.Model):
    """
    Track overall project performance metrics.
    
    Aggregated metrics for Project Manager and Admin dashboards.
    """
    
    project = models.OneToOneField(
        'projects.Project',
        on_delete=models.CASCADE,
        related_name='metrics',
        help_text='Project these metrics belong to'
    )
    
    total_tasks = models.IntegerField(default=0, help_text='Total tasks in project')
    completed_tasks = models.IntegerField(default=0, help_text='Total completed tasks')
    pending_tasks = models.IntegerField(default=0, help_text='Tasks in progress or pending')
    
    overall_acceptance_rate = models.DecimalField(
        max_digits=5, decimal_places=2, default=100.0,
        help_text='Overall project task acceptance rate'
    )
    t1_acceptance_rate = models.DecimalField(
        max_digits=5, decimal_places=2, default=100.0,
        help_text='T1 review acceptance rate'
    )
    t2_acceptance_rate = models.DecimalField(
        max_digits=5, decimal_places=2, default=100.0,
        help_text='T2 review acceptance rate'
    )
    
    tasks_per_day = models.DecimalField(
        max_digits=10, decimal_places=2, default=0.0,
        help_text='Average tasks completed per day'
    )
    avg_turnaround_time = models.DecimalField(
        max_digits=10, decimal_places=2, default=0.0,
        help_text='Average turnaround time in hours'
    )
    
    total_annotators = models.IntegerField(default=0, help_text='Total annotators in project')
    total_team_leads = models.IntegerField(default=0, help_text='Total team leads in project')
    active_assignments = models.IntegerField(default=0, help_text='Currently active task assignments')
    
    total_hours_spent = models.DecimalField(
        max_digits=10, decimal_places=2, default=0.0,
        help_text='Total hours spent on project'
    )
    total_cost = models.DecimalField(
        max_digits=12, decimal_places=2, default=0.0,
        help_text='Total project cost based on pay rates'
    )
    
    calculated_at = models.DateTimeField(auto_now=True)
    period_start = models.DateTimeField(help_text='Start date of metrics period')
    period_end = models.DateTimeField(help_text='End date of metrics period')
    
    class Meta:
        db_table = 'project_metrics'
        app_label = 'core'
        verbose_name = _('Project Metrics')
        verbose_name_plural = _('Project Metrics')
        ordering = ['-calculated_at']
        indexes = [
            models.Index(fields=['project']),
            models.Index(fields=['-calculated_at']),
        ]
    
    def __str__(self):
        return f"{self.project.title} - {self.calculated_at.date()}"


class SystemMetrics(models.Model):
    """
    Track platform-wide metrics for Admin dashboard.
    
    Aggregated metrics across all projects.
    """
    
    total_users = models.IntegerField(default=0, help_text='Total registered users')
    active_users_24h = models.IntegerField(default=0, help_text='Users active in last 24 hours')
    active_users_7d = models.IntegerField(default=0, help_text='Users active in last 7 days')
    total_projects = models.IntegerField(default=0, help_text='Total projects in platform')
    active_projects = models.IntegerField(default=0, help_text='Projects with activity in last 7 days')
    
    total_tasks = models.IntegerField(default=0, help_text='Total tasks across all projects')
    completed_tasks = models.IntegerField(default=0, help_text='Total completed tasks')
    in_progress_tasks = models.IntegerField(default=0, help_text='Tasks currently in progress')
    
    overall_quality_score = models.DecimalField(
        max_digits=5, decimal_places=2, default=100.0,
        help_text='Platform-wide quality score (0-100)'
    )
    avg_acceptance_rate = models.DecimalField(
        max_digits=5, decimal_places=2, default=100.0,
        help_text='Average acceptance rate across projects'
    )
    
    annotations_last_24h = models.IntegerField(default=0, help_text='Annotations completed in last 24 hours')
    reviews_last_24h = models.IntegerField(default=0, help_text='Reviews completed in last 24 hours')
    assignments_last_24h = models.IntegerField(default=0, help_text='Task assignments in last 24 hours')
    
    total_cost = models.DecimalField(
        max_digits=14, decimal_places=2, default=0.0,
        help_text='Total platform cost based on pay rates'
    )
    estimated_revenue = models.DecimalField(
        max_digits=14, decimal_places=2, default=0.0,
        help_text='Estimated revenue from completed tasks'
    )
    
    calculated_at = models.DateTimeField(auto_now=True)
    period_start = models.DateTimeField(help_text='Start date of metrics period')
    period_end = models.DateTimeField(help_text='End date of metrics period')
    
    class Meta:
        db_table = 'system_metrics'
        app_label = 'core'
        verbose_name = _('System Metrics')
        verbose_name_plural = _('System Metrics')
        ordering = ['-calculated_at']
        indexes = [
            models.Index(fields=['-calculated_at']),
        ]
    
    def __str__(self):
        return f"System Metrics - {self.calculated_at.date()}"


class SkillPerformance(models.Model):
    """
    Track performance by user skills.
    
    Helps identify which skills need improvement
    and which users are experts in specific areas.
    """
    
    user = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='skill_performance',
        help_text='User these skills belong to'
    )
    
    skill_name = models.CharField(max_length=100, help_text='Name of the skill (e.g., LiDAR, Tracking)')
    tasks_completed = models.IntegerField(default=0, help_text='Tasks completed using this skill')
    acceptance_rate = models.DecimalField(
        max_digits=5, decimal_places=2, default=100.0,
        help_text='Acceptance rate for tasks with this skill'
    )
    avg_time_per_task = models.DecimalField(
        max_digits=10, decimal_places=2, default=0.0,
        help_text='Average time per task (minutes)'
    )
    quality_score = models.DecimalField(
        max_digits=5, decimal_places=2, default=100.0,
        help_text='Quality score for this skill (0-100)'
    )
    
    calculated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'skill_performance'
        app_label = 'core'
        verbose_name = _('Skill Performance')
        verbose_name_plural = _('Skill Performance')
        ordering = ['-calculated_at']
        unique_together = [['user', 'skill_name', 'calculated_at']]
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['skill_name']),
            models.Index(fields=['-calculated_at']),
            models.Index(fields=['user', 'skill_name']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.skill_name} ({self.quality_score}%)"


class ActivityLog(models.Model):
    """
    Track user activity for dashboards.
    
    Records when users perform actions to show
    activity patterns and identify inactive users.
    """
    
    ACTION_CHOICES = [
        ('login', 'Login'),
        ('task_assigned', 'Task Assigned'),
        ('task_started', 'Task Started'),
        ('task_completed', 'Task Completed'),
        ('task_submitted', 'Task Submitted'),
        ('review_started', 'Review Started'),
        ('review_completed', 'Review Completed'),
        ('task_rejected', 'Task Rejected'),
        ('task_approved', 'Task Approved'),
        ('role_changed', 'Role Changed'),
        ('project_joined', 'Project Joined'),
        ('project_left', 'Project Left'),
    ]
    
    user = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='activity_logs',
        help_text='User who performed action'
    )
    project = models.ForeignKey(
        'projects.Project',
        on_delete=models.CASCADE,
        null=True,
        related_name='activity_logs',
        help_text='Project context (optional)'
    )
    
    action_type = models.CharField(
        max_length=50,
        choices=ACTION_CHOICES,
        help_text='Type of action performed'
    )
    metadata = models.JSONField(
        default=dict,
        help_text='Additional metadata about the action'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'activity_log'
        app_label = 'core'
        verbose_name = _('Activity Log')
        verbose_name_plural = _('Activity Logs')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['project']),
            models.Index(fields=['action_type']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['user', '-created_at']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.get_action_type_display()} ({self.created_at})"