"""
Migration 0004: Add RBAC (Role-Based Access Control) system

This migration creates tables for:
- UserRole: Extends User with role hierarchy and metadata
- ProjectMembership: Tracks user roles per project
- FreePool: Manages available users for assignment
"""

from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('users', '0001_initial'),  # User model
        ('core', '0003_asyncmigrationstatus_add_scheduled_status'),
        ('projects', '0001_initial'),  # Project model
    ]

    operations = [
        migrations.CreateModel(
            name='UserRole',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('role', models.CharField(
                    choices=[
                        ('admin', 'Admin'),
                        ('annotator', 'Annotator'),
                        ('project_manager', 'Project Manager (T2 Reviewer)'),
                        ('team_lead', 'Team Lead (T1 Reviewer)')
                    ],
                    default='annotator',
                    help_text='Base role for user across the platform',
                    max_length=20
                )),
                ('skills', models.JSONField(
                    default=list,
                    help_text="List of skills (e.g., ['LiDAR', '3D Annotation', 'Tracking'])"
                )),
                ('pay_rate', models.DecimalField(
                    blank=True,
                    decimal_places=2,
                    help_text='Hourly or fixed pay rate',
                    max_digits=10,
                    null=True
                )),
                ('rate_type', models.CharField(
                    choices=[('fixed', 'Fixed Rate'), ('hourly', 'Hourly')],
                    default='hourly',
                    help_text='Type of pay rate',
                    max_length=20
                )),
                ('availability', models.CharField(
                    choices=[
                        ('freelance', 'Freelance'),
                        ('full-time', 'Full-time'),
                        ('part-time', 'Part-time')
                    ],
                    default='full-time',
                    help_text='User availability status',
                    max_length=20
                )),
                ('phone', models.CharField(blank=True, max_length=20, null=True)),
                ('location', models.CharField(blank=True, max_length=100, null=True)),
                ('notes', models.TextField(blank=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('user', models.OneToOneField(
                    on_delete=models.deletion.CASCADE,
                    related_name='rbac_role',
                    to=settings.AUTH_USER_MODEL
                )),
            ],
            options={
                'verbose_name': 'User Role',
                'verbose_name_plural': 'User Roles',
                'db_table': 'user_role',
                'indexes': [
                    models.Index(fields=['role'], name='core_user__role_idx'),
                    models.Index(fields=['skills'], name='core_user__skills_idx'),
                ],
            },
        ),
        migrations.CreateModel(
            name='ProjectMembership',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('role_in_project', models.CharField(
                    choices=[
                        ('admin', 'Admin'),
                        ('annotator', 'Annotator'),
                        ('project_manager', 'Project Manager (T2 Reviewer)'),
                        ('team_lead', 'Team Lead (T1 Reviewer)')
                    ],
                    help_text='Override role for this specific project',
                    max_length=20
                )),
                ('added_at', models.DateTimeField(auto_now_add=True)),
                ('is_active', models.BooleanField(default=True)),
                ('added_by', models.ForeignKey(
                    blank=True,
                    null=True,
                    on_delete=models.deletion.SET_NULL,
                    related_name='added_memberships',
                    to=settings.AUTH_USER_MODEL
                )),
                ('project', models.ForeignKey(
                    on_delete=models.deletion.CASCADE,
                    related_name='memberships',
                    to='projects.project'
                )),
                ('user_role', models.ForeignKey(
                    on_delete=models.deletion.CASCADE,
                    related_name='project_memberships',
                    to='core.userrole'
                )),
            ],
            options={
                'verbose_name': 'Project Membership',
                'verbose_name_plural': 'Project Memberships',
                'db_table': 'project_membership',
                'indexes': [
                    models.Index(fields=['project', 'is_active'], name='core_proj__project_active_idx'),
                    models.Index(fields=['role_in_project'], name='core_proj__role_idx'),
                ],
            },
        ),
        migrations.CreateModel(
            name='FreePool',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('is_available', models.BooleanField(
                    default=True,
                    help_text='Whether user is available for new project assignments'
                )),
                ('current_project_ids', models.JSONField(
                    default=list,
                    help_text='List of project IDs user is currently assigned to'
                )),
                ('skills', models.JSONField(
                    default=list,
                    help_text='Denormalized skills for quick filtering'
                )),
                ('pay_rate', models.DecimalField(
                    blank=True,
                    decimal_places=2,
                    help_text='Denormalized pay rate for quick filtering',
                    max_digits=10,
                    null=True
                )),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('user_role', models.OneToOneField(
                    on_delete=models.deletion.CASCADE,
                    related_name='free_pool',
                    to='core.userrole'
                )),
            ],
            options={
                'verbose_name': 'Free Pool User',
                'verbose_name_plural': 'Free Pool Users',
                'db_table': 'free_pool',
                'indexes': [
                    models.Index(fields=['is_available'], name='core_free__available_idx'),
                    models.Index(fields=['skills'], name='core_free__skills_idx'),
                ],
            },
        ),
        migrations.AlterUniqueTogether(
            name='projectmembership',
            unique_together={('project', 'user_role')},
        ),
    ]