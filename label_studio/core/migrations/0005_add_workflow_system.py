"""
Add workflow system for task routing and review process

This migration creates tables for:
- TaskReview: Track task reviews by reviewers
- WorkflowHistory: Audit trail of state transitions
- TaskAssignment: Manage task assignments and queues
"""

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0004_add_rbac_system'),
        ('tasks', '0001_initial'),
        ('projects', '0001_initial'),
        ('users', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='TaskReview',
            fields=[
                ('id', models.BigAutoField(editable=False, primary_key=True, serialize=False)),
                ('action', models.CharField(choices=[('approved', 'Approved'), ('rejected', 'Rejected'), ('skipped', 'Skipped')], help_text='Action taken during review', max_length=20)),
                ('review_stage', models.CharField(choices=[('t1', 'T1 Review (Team Lead)'), ('t2', 'T2 Review (Project Manager)')], help_text='Stage at which review was performed', max_length=20)),
                ('feedback', models.TextField(blank=True, help_text='Feedback provided to annotator')),
                ('feedback_data', models.JSONField(default=dict, help_text='Structured feedback data (e.g., issue categories, severity)')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('annotation', models.ForeignKey(help_text='The annotation being reviewed', null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='reviews', to='tasks.annotation')),
                ('reviewer', models.ForeignKey(help_text='The user who performed the review', null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='task_reviews', to='users.user')),
                ('task', models.ForeignKey(help_text='The task being reviewed', on_delete=django.db.models.deletion.CASCADE, related_name='reviews', to='tasks.task')),
            ],
            options={
                'verbose_name': 'Task Review',
                'verbose_name_plural': 'Task Reviews',
                'db_table': 'task_review',
                'ordering': ['-created_at'],
                'indexes': [
                    models.Index(fields=['task'], name='task_r_task_idx'),
                    models.Index(fields=['reviewer'], name='task_r_reviewer_idx'),
                    models.Index(fields=['review_stage'], name='task_r_stage_idx'),
                    models.Index(fields=['action'], name='task_r_action_idx'),
                    models.Index(fields=['-created_at'], name='task_r_created_idx'),
                ],
            },
        ),
        migrations.CreateModel(
            name='WorkflowHistory',
            fields=[
                ('id', models.BigAutoField(editable=False, primary_key=True, serialize=False)),
                ('from_stage', models.CharField(blank=True, help_text='Previous workflow state', max_length=50)),
                ('to_stage', models.CharField(help_text='New workflow state', max_length=50)),
                ('transition_type', models.CharField(help_text='Type of transition (e.g., submission, approval, rejection, assignment)', max_length=50)),
                ('metadata', models.JSONField(default=dict, help_text='Additional metadata about the transition')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('annotation', models.ForeignKey(help_text='Annotation associated with state change', null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='workflow_history', to='tasks.annotation')),
                ('changed_by', models.ForeignKey(help_text='User who triggered state change', null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='workflow_changes', to='users.user')),
                ('task', models.ForeignKey(help_text='The task that changed state', on_delete=django.db.models.deletion.CASCADE, related_name='workflow_history', to='tasks.task')),
            ],
            options={
                'verbose_name': 'Workflow History',
                'verbose_name_plural': 'Workflow Histories',
                'db_table': 'workflow_history',
                'ordering': ['-created_at'],
                'indexes': [
                    models.Index(fields=['task'], name='wh_task_idx'),
                    models.Index(fields=['changed_by'], name='wh_changed_by_idx'),
                    models.Index(fields=['to_stage'], name='wh_to_stage_idx'),
                    models.Index(fields=['-created_at'], name='wh_created_idx'),
                ],
            },
        ),
        migrations.CreateModel(
            name='TaskAssignment',
            fields=[
                ('id', models.BigAutoField(editable=False, primary_key=True, serialize=False)),
                ('assigned_role', models.CharField(choices=[('admin', 'Admin'), ('project_manager', 'Project Manager'), ('team_lead', 'Team Lead'), ('annotator', 'Annotator')], help_text="Role of user at time of assignment", max_length=20)),
                ('status', models.CharField(choices=[('pending', 'Pending'), ('in_progress', 'In Progress'), ('completed', 'Completed'), ('reassigned', 'Reassigned')], default='pending', help_text='Status of assignment', max_length=20)),
                ('priority', models.IntegerField(default=0, help_text='Priority for ordering (higher = more urgent)')),
                ('due_date', models.DateTimeField(blank=True, help_text='Deadline for task completion', null=True)),
                ('assigned_at', models.DateTimeField(auto_now_add=True)),
                ('completed_at', models.DateTimeField(blank=True, null=True)),
                ('reassigned_at', models.DateTimeField(blank=True, null=True)),
                ('assigned_by', models.ForeignKey(help_text='User who made the assignment', null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='assigned_tasks_by', to='users.user')),
                ('assigned_to', models.ForeignKey(help_text='User task is assigned to', on_delete=django.db.models.deletion.CASCADE, related_name='assigned_tasks', to='users.user')),
                ('project', models.ForeignKey(help_text='Project task belongs to', on_delete=django.db.models.deletion.CASCADE, related_name='task_assignments', to='projects.project')),
                ('task', models.ForeignKey(help_text='The task being assigned', on_delete=django.db.models.deletion.CASCADE, related_name='assignments', to='tasks.task')),
            ],
            options={
                'verbose_name': 'Task Assignment',
                'verbose_name_plural': 'Task Assignments',
                'db_table': 'task_assignment',
                'ordering': ['priority', '-assigned_at'],
                'indexes': [
                    models.Index(fields=['task'], name='ta_task_idx'),
                    models.Index(fields=['assigned_to'], name='ta_assigned_to_idx'),
                    models.Index(fields=['project'], name='ta_project_idx'),
                    models.Index(fields=['status'], name='ta_status_idx'),
                    models.Index(fields=['priority', '-assigned_at'], name='ta_priority_idx'),
                    models.Index(fields=['assigned_to', 'status', 'priority'], name='ta_queue_idx'),
                ],
            },
        ),
    ]