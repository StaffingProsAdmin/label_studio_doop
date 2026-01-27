"""
Add analytics system for dashboards

This migration creates tables for:
- UserPerformanceMetrics: Individual user performance tracking
- ProjectMetrics: Project-wide metrics
- SystemMetrics: Platform-wide metrics
- SkillPerformance: Skill-based performance tracking
- ActivityLog: User activity tracking
"""

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0005_add_workflow_system'),
        ('tasks', '0001_initial'),
        ('projects', '0001_initial'),
        ('users', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='UserPerformanceMetrics',
            fields=[
                ('id', models.BigAutoField(editable=False, primary_key=True, serialize=False)),
                ('tasks_completed', models.IntegerField(default=0, help_text='Total tasks completed by user')),
                ('tasks_submitted', models.IntegerField(default=0, help_text='Total tasks submitted for review')),
                ('tasks_rejected', models.IntegerField(default=0, help_text='Total tasks rejected (returned for rework)')),
                ('tasks_reworked', models.IntegerField(default=0, help_text='Total tasks that went through rework')),
                ('total_annotation_time', models.IntegerField(default=0, help_text='Total time spent annotating (seconds)')),
                ('total_review_time', models.IntegerField(default=0, help_text='Total time spent reviewing (seconds)')),
                ('acceptance_rate', models.DecimalField(decimal_places=2, default=100.0, max_digits=5, help_text='Percentage of tasks accepted on first submission')),
                ('avg_rejection_rate', models.DecimalField(decimal_places=2, default=0.0, max_digits=5, help_text='Percentage of tasks rejected')),
                ('reviews_performed', models.IntegerField(default=0, help_text='Total reviews performed by user')),
                ('reviews_approved', models.IntegerField(default=0, help_text='Tasks approved by reviewer')),
                ('reviews_rejected', models.IntegerField(default=0, help_text='Tasks rejected by reviewer')),
                ('calculated_at', models.DateTimeField(auto_now=True)),
                ('period_start', models.DateTimeField(help_text='Start date of metrics period')),
                ('period_end', models.DateTimeField(help_text='End date of metrics period')),
                ('project', models.ForeignKey(help_text='Project context for metrics', on_delete=django.db.models.deletion.CASCADE, related_name='user_performance_metrics', to='projects.project')),
                ('user', models.OneToOneField(help_text='User these metrics belong to', on_delete=django.db.models.deletion.CASCADE, related_name='performance_metrics', to='users.user')),
            ],
            options={
                'verbose_name': 'User Performance Metrics',
                'verbose_name_plural': 'User Performance Metrics',
                'db_table': 'user_performance_metrics',
                'ordering': ['-calculated_at'],
                'indexes': [
                    models.Index(fields=['user'], name='upm_user_idx'),
                    models.Index(fields=['project'], name='upm_project_idx'),
                    models.Index(fields=['-calculated_at'], name='upm_calculated_idx'),
                    models.Index(fields=['project', 'user'], name='upm_project_user_idx'),
                ],
            },
        ),
        migrations.CreateModel(
            name='ProjectMetrics',
            fields=[
                ('id', models.BigAutoField(editable=False, primary_key=True, serialize=False)),
                ('total_tasks', models.IntegerField(default=0, help_text='Total tasks in project')),
                ('completed_tasks', models.IntegerField(default=0, help_text='Total completed tasks')),
                ('pending_tasks', models.IntegerField(default=0, help_text='Tasks in progress or pending')),
                ('overall_acceptance_rate', models.DecimalField(decimal_places=2, default=100.0, max_digits=5, help_text='Overall project task acceptance rate')),
                ('t1_acceptance_rate', models.DecimalField(decimal_places=2, default=100.0, max_digits=5, help_text='T1 review acceptance rate')),
                ('t2_acceptance_rate', models.DecimalField(decimal_places=2, default=100.0, max_digits=5, help_text='T2 review acceptance rate')),
                ('tasks_per_day', models.DecimalField(decimal_places=2, default=0.0, max_digits=10, help_text='Average tasks completed per day')),
                ('avg_turnaround_time', models.DecimalField(decimal_places=2, default=0.0, max_digits=10, help_text='Average turnaround time in hours')),
                ('total_annotators', models.IntegerField(default=0, help_text='Total annotators in project')),
                ('total_team_leads', models.IntegerField(default=0, help_text='Total team leads in project')),
                ('active_assignments', models.IntegerField(default=0, help_text='Currently active task assignments')),
                ('total_hours_spent', models.DecimalField(decimal_places=2, default=0.0, max_digits=10, help_text='Total hours spent on project')),
                ('total_cost', models.DecimalField(decimal_places=2, default=0.0, max_digits=12, help_text='Total project cost based on pay rates')),
                ('calculated_at', models.DateTimeField(auto_now=True)),
                ('period_start', models.DateTimeField(help_text='Start date of metrics period')),
                ('period_end', models.DateTimeField(help_text='End date of metrics period')),
                ('project', models.OneToOneField(help_text='Project these metrics belong to', on_delete=django.db.models.deletion.CASCADE, related_name='metrics', to='projects.project')),
            ],
            options={
                'verbose_name': 'Project Metrics',
                'verbose_name_plural': 'Project Metrics',
                'db_table': 'project_metrics',
                'ordering': ['-calculated_at'],
                'indexes': [
                    models.Index(fields=['project'], name='pm_project_idx'),
                    models.Index(fields=['-calculated_at'], name='pm_calculated_idx'),
                ],
            },
        ),
        migrations.CreateModel(
            name='SystemMetrics',
            fields=[
                ('id', models.BigAutoField(editable=False, primary_key=True, serialize=False)),
                ('total_users', models.IntegerField(default=0, help_text='Total registered users')),
                ('active_users_24h', models.IntegerField(default=0, help_text='Users active in last 24 hours')),
                ('active_users_7d', models.IntegerField(default=0, help_text='Users active in last 7 days')),
                ('total_projects', models.IntegerField(default=0, help_text='Total projects in platform')),
                ('active_projects', models.IntegerField(default=0, help_text='Projects with activity in last 7 days')),
                ('total_tasks', models.IntegerField(default=0, help_text='Total tasks across all projects')),
                ('completed_tasks', models.IntegerField(default=0, help_text='Total completed tasks')),
                ('in_progress_tasks', models.IntegerField(default=0, help_text='Tasks currently in progress')),
                ('overall_quality_score', models.DecimalField(decimal_places=2, default=100.0, max_digits=5, help_text='Platform-wide quality score (0-100)')),
                ('avg_acceptance_rate', models.DecimalField(decimal_places=2, default=100.0, max_digits=5, help_text='Average acceptance rate across projects')),
                ('annotations_last_24h', models.IntegerField(default=0, help_text='Annotations completed in last 24 hours')),
                ('reviews_last_24h', models.IntegerField(default=0, help_text='Reviews completed in last 24 hours')),
                ('assignments_last_24h', models.IntegerField(default=0, help_text='Task assignments in last 24 hours')),
                ('total_cost', models.DecimalField(decimal_places=2, default=0.0, max_digits=14, help_text='Total platform cost based on pay rates')),
                ('estimated_revenue', models.DecimalField(decimal_places=2, default=0.0, max_digits=14, help_text='Estimated revenue from completed tasks')),
                ('calculated_at', models.DateTimeField(auto_now=True)),
                ('period_start', models.DateTimeField(help_text='Start date of metrics period')),
                ('period_end', models.DateTimeField(help_text='End date of metrics period')),
            ],
            options={
                'verbose_name': 'System Metrics',
                'verbose_name_plural': 'System Metrics',
                'db_table': 'system_metrics',
                'ordering': ['-calculated_at'],
                'indexes': [
                    models.Index(fields=['-calculated_at'], name='sm_calculated_idx'),
                ],
            },
        ),
        migrations.CreateModel(
            name='SkillPerformance',
            fields=[
                ('id', models.BigAutoField(editable=False, primary_key=True, serialize=False)),
                ('skill_name', models.CharField(help_text='Name of skill (e.g., LiDAR, Tracking)', max_length=100)),
                ('tasks_completed', models.IntegerField(default=0, help_text='Tasks completed using this skill')),
                ('acceptance_rate', models.DecimalField(decimal_places=2, default=100.0, max_digits=5, help_text='Acceptance rate for tasks with this skill')),
                ('avg_time_per_task', models.DecimalField(decimal_places=2, default=0.0, max_digits=10, help_text='Average time per task (minutes)')),
                ('quality_score', models.DecimalField(decimal_places=2, default=100.0, max_digits=5, help_text='Quality score for this skill (0-100)')),
                ('calculated_at', models.DateTimeField(auto_now=True)),
                ('user', models.ForeignKey(help_text='User these skills belong to', on_delete=django.db.models.deletion.CASCADE, related_name='skill_performance', to='users.user')),
            ],
            options={
                'verbose_name': 'Skill Performance',
                'verbose_name_plural': 'Skill Performance',
                'db_table': 'skill_performance',
                'ordering': ['-calculated_at'],
                'unique_together': {('user', 'skill_name', 'calculated_at')},
                'indexes': [
                    models.Index(fields=['user'], name='sp_user_idx'),
                    models.Index(fields=['skill_name'], name='sp_skill_idx'),
                    models.Index(fields=['-calculated_at'], name='sp_calculated_idx'),
                    models.Index(fields=['user', 'skill_name'], name='sp_user_skill_idx'),
                ],
            },
        ),
        migrations.CreateModel(
            name='ActivityLog',
            fields=[
                ('id', models.BigAutoField(editable=False, primary_key=True, serialize=False)),
                ('action_type', models.CharField(choices=[('login', 'Login'), ('task_assigned', 'Task Assigned'), ('task_started', 'Task Started'), ('task_completed', 'Task Completed'), ('task_submitted', 'Task Submitted'), ('review_started', 'Review Started'), ('review_completed', 'Review Completed'), ('task_rejected', 'Task Rejected'), ('task_approved', 'Task Approved'), ('role_changed', 'Role Changed'), ('project_joined', 'Project Joined'), ('project_left', 'Project Left')], help_text='Type of action performed', max_length=50)),
                ('metadata', models.JSONField(default=dict, help_text='Additional metadata about the action')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('project', models.ForeignKey(help_text='Project context (optional)', null=True, on_delete=django.db.models.deletion.CASCADE, related_name='activity_logs', to='projects.project')),
                ('user', models.ForeignKey(help_text='User who performed action', on_delete=django.db.models.deletion.CASCADE, related_name='activity_logs', to='users.user')),
            ],
            options={
                'verbose_name': 'Activity Log',
                'verbose_name_plural': 'Activity Logs',
                'db_table': 'activity_log',
                'ordering': ['-created_at'],
                'indexes': [
                    models.Index(fields=['user'], name='al_user_idx'),
                    models.Index(fields=['project'], name='al_project_idx'),
                    models.Index(fields=['action_type'], name='al_action_idx'),
                    models.Index(fields=['-created_at'], name='al_created_idx'),
                    models.Index(fields=['user', '-created_at'], name='al_user_created_idx'),
                ],
            },
        ),
    ]