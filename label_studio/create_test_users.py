#!/usr/bin/env python
"""
Quick script to create test users for RBAC system testing.
Bypasses migration issues by directly creating users in database.
"""

import os
import sys
import django

# Setup Django environment
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'label_studio.settings.label_studio')
django.setup()

from django.contrib.auth import get_user_model
from django.core.exceptions import ObjectDoesNotExist
from core.models.rbac import Role, FreePool
from organizations.models import Organization, OrganizationMember

User = get_user_model()


def create_organization():
    """Create or get default organization"""
    try:
        # Try to get existing organization
        org = Organization.objects.first()
        if org:
            print(f"✓ Using existing organization: {org.title}")
            return org
        
        # Create new organization
        org = Organization.objects.create(
            title="Default Organization",
            token='default-org-token-' + str(os.getpid()),
            user_id=1  # Will be updated
        )
        print(f"✓ Created organization: {org.title}")
        return org
    except Exception as e:
        print(f"✗ Error creating organization: {e}")
        raise


def get_or_create_role(role_name):
    """Get or create role"""
    try:
        role = Role.objects.get(name=role_name)
        return role
    except Role.DoesNotExist:
        # Create role if RBAC migration hasn't run
        role = Role.objects.create(name=role_name)
        print(f"✓ Created role: {role_name}")
        return role


def create_test_users():
    """Create test users with different roles"""
    
    # Create organization first
    org = create_organization()
    
    # Define users to create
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
                print(f"⚠ User already exists: {user.username}")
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
            print(f"✓ Created user: {user.username}")
            
            # Get or create role
            role = get_or_create_role(user_data['role'])
            
            # Assign role (if UserRole model exists)
            try:
                from core.models.rbac import UserRole
                UserRole.objects.create(
                    user=user,
                    role=role,
                    skills=['LiDAR', 'Tracking'],
                    pay_rate=20.0,
                    availability='full-time',
                    rate_type='hourly'
                )
                print(f"  ✓ Assigned role: {role.name}")
            except Exception as e:
                # If UserRole doesn't exist, try to set directly on user
                try:
                    user.role = role
                    user.skills = ['LiDAR', 'Tracking']
                    user.pay_rate = 20.0
                    user.save()
                    print(f"  ✓ Assigned role: {role.name}")
                except Exception as e2:
                    print(f"  ⚠ Could not assign role: {e2}")
            
            # Add to organization
            try:
                OrganizationMember.objects.create(
                    organization=org,
                    user=user,
                    is_active=True
                )
                print(f"  ✓ Added to organization")
            except Exception as e:
                print(f"  ⚠ Could not add to organization: {e}")
            
            # Add to free pool
            try:
                FreePool.objects.create(
                    user=user,
                    is_available=True,
                    skills=['LiDAR', 'Tracking'],
                    pay_rate=20.0
                )
                print(f"  ✓ Added to free pool")
            except Exception as e:
                print(f"  ⚠ Could not add to free pool: {e}")
            
            created_users.append(user)
            
        except Exception as e:
            print(f"✗ Error creating user {user_data['username']}: {e}")
            continue
    
    return created_users


def print_credentials(users):
    """Print user credentials"""
    print("\n" + "="*80)
    print("TEST USER CREDENTIALS")
    print("="*80)
    print("\nUse these credentials to login at: http://localhost:3000\n")
    print(f"{'Role':<20} {'Username':<20} {'Password':<20}")
    print("-" * 60)
    
    for user in users:
        # Get role name
        role_name = "Unknown"
        try:
            from core.models.rbac import UserRole
            try:
                role_name = UserRole.objects.get(user=user).role.name
            except UserRole.DoesNotExist:
                role_name = getattr(user, 'role', 'Unknown')
        except Exception:
            role_name = getattr(user, 'role', 'Unknown')
        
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
        
        print(f"{role_name:<20} {user.username:<20} {password:<20}")
    
    print("\n" + "="*80)
    print("ACCESSING MULTIPLE USERS:")
    print("="*80)
    print("Use incognito/private windows or different browsers to test different roles simultaneously.")
    print("\n" + "="*80 + "\n")


if __name__ == '__main__':
    print("\n" + "="*80)
    print("LABEL STUDIO RBAC - TEST USER CREATION SCRIPT")
    print("="*80 + "\n")
    
    try:
        users = create_test_users()
        
        if users:
            print_credentials(users)
            print(f"\n✅ Successfully created {len(users)} test users!")
            print("✅ You can now login with these credentials at http://localhost:3000\n")
        else:
            print("\n⚠ No new users created. Users may already exist.\n")
            
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)