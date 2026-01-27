"""
Django management command to create test users for RBAC system testing.
Usage: python manage.py create_test_users
"""

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from core.models import FreePool, UserRole, Role
from organizations.models import Organization, OrganizationMember


class Command(BaseCommand):
    help = 'Create test users for RBAC system testing'

    def handle(self, *args, **options):
        self.stdout.write("\n" + "="*80)
        self.stdout.write("LABEL STUDIO RBAC - TEST USER CREATION")
        self.stdout.write("="*80 + "\n")
        
        # Create or get organization
        org = self._create_or_get_organization()
        
        # Create test users
        users = self._create_test_users(org)
        
        # Print credentials
        if users:
            self._print_credentials(users)
            self.stdout.write(f"\n✅ Successfully created {len(users)} test users!")
            self.stdout.write("✅ You can now login with these credentials at http://localhost:3000\n")
        else:
            self.stdout.write("\n⚠ No new users created. Users may already exist.\n")
    
    def _create_or_get_organization(self):
        """Create or get default organization"""
        try:
            org = Organization.objects.first()
            if org:
                self.stdout.write(f"✓ Using existing organization: {org.title}")
                return org
            
            org = Organization.objects.create(
                title="Default Organization",
                token='default-org-token-test-users'
            )
            self.stdout.write(f"✓ Created organization: {org.title}")
            return org
        except Exception as e:
            self.stderr.write(f"✗ Error creating organization: {e}")
            raise
    
    def _get_role_value(self, role_name):
        """Get role value from Role TextChoices"""
        # Map role name to Role enum value
        role_map = {
            'admin': Role.ADMIN,
            'project_manager': Role.PROJECT_MANAGER,
            'team_lead': Role.TEAM_LEAD,
            'annotator': Role.ANNOTATOR
        }
        return role_map.get(role_name, Role.ANNOTATOR)
    
    def _create_test_users(self, org):
        """Create test users with different roles"""
        User = get_user_model()
        
        users_to_create = [
            {
                'username': 'admin',
                'email': 'admin@test.com',
                'password': 'admin123',
                'first_name': 'Admin',
                'last_name': 'User',
                'role': 'admin'
            },
            {
                'username': 'project_manager',
                'email': 'pm@test.com',
                'password': 'pm123',
                'first_name': 'Project',
                'last_name': 'Manager',
                'role': 'project_manager'
            },
            {
                'username': 'team_lead',
                'email': 'tl@test.com',
                'password': 'tl123',
                'first_name': 'Team',
                'last_name': 'Lead',
                'role': 'team_lead'
            },
            {
                'username': 'annotator',
                'email': 'annotator@test.com',
                'password': 'annotator123',
                'first_name': 'Annotator',
                'last_name': 'User',
                'role': 'annotator'
            }
        ]
        
        created_users = []
        
        for user_data in users_to_create:
            try:
                # Check if user already exists
                if User.objects.filter(username=user_data['username']).exists():
                    user = User.objects.get(username=user_data['username'])
                    self.stdout.write(f"⚠ User already exists: {user.username}")
                    created_users.append(user)
                    continue
                
                # Create user
                user = User.objects.create_user(
                    username=user_data['username'],
                    email=user_data['email'],
                    password=user_data['password'],
                    first_name=user_data['first_name'],
                    last_name=user_data['last_name']
                )
                self.stdout.write(f"✓ Created user: {user.username}")
                
                # Get role value
                role_value = self._get_role_value(user_data['role'])
                
                # Assign role using UserRole
                try:
                    user_role = UserRole.objects.create(
                        user=user,
                        role=role_value,
                        skills=['LiDAR', 'Tracking'],
                        pay_rate=20.0,
                        availability='full-time',
                        rate_type='hourly'
                    )
                    self.stdout.write(f"  ✓ Assigned role: {user_data['role']}")
                except Exception as e:
                    # Fallback: try to set directly on user
                    try:
                        user.role = role_value
                        user.skills = ['LiDAR', 'Tracking']
                        user.pay_rate = 20.0
                        user.save()
                        self.stdout.write(f"  ✓ Assigned role: {user_data['role']}")
                    except Exception as e2:
                        self.stderr.write(f"  ✗ Could not assign role: {e2}")
                
                # Add to organization
                try:
                    OrganizationMember.objects.create(
                        organization=org,
                        user=user,
                        is_active=True
                    )
                    self.stdout.write(f"  ✓ Added to organization")
                except Exception as e:
                    self.stderr.write(f"  ✗ Could not add to organization: {e}")
                
                # Add to free pool
                try:
                    FreePool.objects.create(
                        user=user,
                        is_available=True,
                        skills=['LiDAR', 'Tracking'],
                        pay_rate=20.0
                    )
                    self.stdout.write(f"  ✓ Added to free pool")
                except Exception as e:
                    self.stderr.write(f"  ✗ Could not add to free pool: {e}")
                
                created_users.append(user)
                
            except Exception as e:
                self.stderr.write(f"✗ Error creating user {user_data['username']}: {e}")
                continue
        
        return created_users
    
    def _print_credentials(self, users):
        """Print user credentials"""
        self.stdout.write("\n" + "="*80)
        self.stdout.write("TEST USER CREDENTIALS")
        self.stdout.write("="*80)
        self.stdout.write("\nUse these credentials to login at: http://localhost:3000\n")
        self.stdout.write(f"{'Role':<20} {'Username':<20} {'Password':<20}")
        self.stdout.write("-" * 60)
        
        for user in users:
            # Get role name
            role_name = "Unknown"
            try:
                user_role = UserRole.objects.filter(user=user).first()
                if user_role:
                    # Convert role value to display name
                    role_value = user_role.role
                    role_names = {
                        Role.ADMIN: 'Admin',
                        Role.PROJECT_MANAGER: 'Project Manager',
                        Role.TEAM_LEAD: 'Team Lead',
                        Role.ANNOTATOR: 'Annotator'
                    }
                    role_name = role_names.get(role_value, 'Unknown')
            except Exception:
                try:
                    role_value = getattr(user, 'role', None)
                    if role_value:
                        role_names = {
                            Role.ADMIN: 'Admin',
                            Role.PROJECT_MANAGER: 'Project Manager',
                            Role.TEAM_LEAD: 'Team Lead',
                            Role.ANNOTATOR: 'Annotator'
                        }
                        role_name = role_names.get(role_value, 'Unknown')
                except Exception:
                    pass
            
            # Get password from our predefined list
            password = ""
            if user.username == 'admin':
                password = 'admin123'
            elif user.username == 'project_manager':
                password = 'pm123'
            elif user.username == 'team_lead':
                password = 'tl123'
            elif user.username == 'annotator':
                password = 'annotator123'
            
            self.stdout.write(f"{role_name:<20} {user.username:<20} {password:<20}")
        
        self.stdout.write("\n" + "="*80)
        self.stdout.write("ACCESSING MULTIPLE USERS:")
        self.stdout.write("="*80)
        self.stdout.write("Use incognito/private windows or different browsers to test different roles simultaneously.")
        self.stdout.write("\n" + "="*80 + "\n")