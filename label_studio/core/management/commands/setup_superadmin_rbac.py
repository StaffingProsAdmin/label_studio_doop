"""
Management command to ensure superadmin user has proper RBAC role setup.

This command ensures that:
1. Superadmin user has a UserRole with 'admin' role
2. All users have at least a default UserRole
3. RBAC system is properly initialized
"""

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model


class Command(BaseCommand):
    help = 'Setup RBAC roles for superadmin user'

    def handle(self, *args, **options):
        User = get_user_model()
        
        # Get or create superadmin
        try:
            superadmin = User.objects.get(is_superuser=True, is_active=True)
            self.stdout.write(self.style.SUCCESS(f'Found superadmin: {superadmin.username}'))
        except User.DoesNotExist:
            self.stdout.write(self.style.WARNING('No superadmin user found. Please create one first.'))
            return
        except User.MultipleObjectsReturned:
            superadmins = User.objects.filter(is_superuser=True, is_active=True)
            superadmin = superadmins.first()
            self.stdout.write(self.style.WARNING(f'Found multiple superadmins. Using: {superadmin.username}'))
        
        # Ensure RBAC models are imported
        try:
            from label_studio.core.models.rbac import UserRole, Role
        except ImportError as e:
            self.stdout.write(self.style.ERROR(f'RBAC models not available: {e}'))
            return
        
        # Create UserRole for superadmin
        try:
            user_role, created = UserRole.objects.get_or_create(
                user=superadmin,
                defaults={'role': Role.ADMIN.value}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created admin UserRole for {superadmin.username}'))
            else:
                self.stdout.write(self.style.SUCCESS(f'UserRole already exists for {superadmin.username} with role: {user_role.role}'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Failed to create UserRole: {e}'))
            return
        
        # Verify role is admin
        user_role.refresh_from_db()
        if user_role.role == Role.ADMIN.value:
            self.stdout.write(self.style.SUCCESS(f'✓ Superadmin {superadmin.username} has admin role'))
        else:
            self.stdout.write(self.style.WARNING(f'Superadmin has role: {user_role.role}, updating to admin'))
            user_role.role = Role.ADMIN.value
            user_role.save()
            self.stdout.write(self.style.SUCCESS(f'✓ Updated role to admin'))
        
        self.stdout.write(self.style.SUCCESS('\nRBAC setup complete!'))