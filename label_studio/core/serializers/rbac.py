"""
RBAC Serializers for API responses

These serializers handle serialization and validation for RBAC-related models.
"""

from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _

from core.models import Role, UserRole, ProjectMembership, FreePool

User = get_user_model()


class UserRoleSerializer(serializers.ModelSerializer):
    """
    Serializer for UserRole model.
    
    Handles creation, updates, and display of user role information.
    """
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.CharField(source='user.email', read_only=True)
    full_name = serializers.CharField(source='user.get_full_name', read_only=True)
    
    # Hide sensitive fields in responses
    class Meta:
        model = UserRole
        fields = [
            'id',
            'username',
            'email',
            'full_name',
            'role',
            'skills',
            'pay_rate',
            'rate_type',
            'availability',
            'phone',
            'location',
            'notes',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate_skills(self, value):
        """Validate skills are strings and not empty"""
        if not isinstance(value, list):
            raise serializers.ValidationError("Skills must be a list.")
        
        for skill in value:
            if not isinstance(skill, str) or not skill.strip():
                raise serializers.ValidationError("Each skill must be a non-empty string.")
        
        return value
    
    def validate_role(self, value):
        """Validate role exists in Role choices"""
        valid_roles = [role[0] for role in Role.choices]
        if value not in valid_roles:
            raise serializers.ValidationError(
                f"Invalid role. Valid options: {', '.join(valid_roles)}"
            )
        return value


class UserRoleCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating new users with roles.
    
    Includes user creation fields and role assignment.
    """
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    first_name = serializers.CharField(max_length=30, required=False)
    last_name = serializers.CharField(max_length=150, required=False)
    
    class Meta:
        model = UserRole
        fields = [
            'username',
            'email',
            'password',
            'first_name',
            'last_name',
            'role',
            'skills',
            'pay_rate',
            'rate_type',
            'availability',
            'phone',
            'location',
            'notes',
        ]
    
    def validate_email(self, value):
        """Check if email is already in use"""
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value
    
    def validate_username(self, value):
        """Check if username is already in use"""
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("A user with this username already exists.")
        return value
    
    def create(self, validated_data):
        """Create user and associated UserRole"""
        # Extract user fields
        password = validated_data.pop('password')
        first_name = validated_data.pop('first_name', '')
        last_name = validated_data.pop('last_name', '')
        
        # Create user
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=password,
            first_name=first_name,
            last_name=last_name,
        )
        
        # Create user role
        user_role = UserRole.objects.create(user=user, **validated_data)
        
        # Add to free pool
        FreePool.objects.create(
            user_role=user_role,
            is_available=True,
            skills=validated_data.get('skills', []),
            pay_rate=validated_data.get('pay_rate')
        )
        
        return user_role


class UserRoleUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for updating existing user roles.
    
    Allows updating role and metadata.
    """
    class Meta:
        model = UserRole
        fields = [
            'role',
            'skills',
            'pay_rate',
            'rate_type',
            'availability',
            'phone',
            'location',
            'notes',
        ]
    
    def validate_role(self, value):
        """Validate role exists in Role choices"""
        valid_roles = [role[0] for role in Role.choices]
        if value not in valid_roles:
            raise serializers.ValidationError(
                f"Invalid role. Valid options: {', '.join(valid_roles)}"
            )
        return value


class ProjectMembershipSerializer(serializers.ModelSerializer):
    """
    Serializer for ProjectMembership model.
    
    Tracks user roles within specific projects.
    """
    username = serializers.CharField(source='user_role.user.username', read_only=True)
    user_email = serializers.CharField(source='user_role.user.email', read_only=True)
    user_full_name = serializers.CharField(source='user_role.user.get_full_name', read_only=True)
    project_title = serializers.CharField(source='project.title', read_only=True)
    added_by_username = serializers.CharField(source='added_by.username', read_only=True, allow_null=True)
    
    class Meta:
        model = ProjectMembership
        fields = [
            'id',
            'project',
            'project_title',
            'username',
            'user_email',
            'user_full_name',
            'user_role',
            'role_in_project',
            'added_by',
            'added_by_username',
            'added_at',
            'is_active',
        ]
        read_only_fields = ['id', 'added_by', 'added_at']


class ProjectMembershipCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for adding users to projects.
    
    Validates that the user can be added to the project.
    """
    class Meta:
        model = ProjectMembership
        fields = ['project', 'user_role', 'role_in_project']
    
    def validate_user_role(self, value):
        """Validate user exists"""
        if not UserRole.objects.filter(id=value.id).exists():
            raise serializers.ValidationError("User role does not exist.")
        return value
    
    def validate_project(self, value):
        """Validate project exists"""
        from label_studio.projects.models import Project
        if not Project.objects.filter(id=value.id).exists():
            raise serializers.ValidationError("Project does not exist.")
        return value
    
    def validate(self, attrs):
        """Check for duplicate membership"""
        if ProjectMembership.objects.filter(
            project=attrs['project'],
            user_role=attrs['user_role'],
            is_active=True
        ).exists():
            raise serializers.ValidationError(
                "User is already a member of this project."
            )
        return attrs


class FreePoolSerializer(serializers.ModelSerializer):
    """
    Serializer for FreePool model.
    
    Displays available users with their skills and availability.
    """
    username = serializers.CharField(source='user_role.user.username', read_only=True)
    email = serializers.CharField(source='user_role.user.email', read_only=True)
    full_name = serializers.CharField(source='user_role.user.get_full_name', read_only=True)
    base_role = serializers.CharField(source='user_role.role', read_only=True)
    availability_status = serializers.CharField(source='user_role.availability', read_only=True)
    
    class Meta:
        model = FreePool
        fields = [
            'id',
            'username',
            'email',
            'full_name',
            'base_role',
            'availability_status',
            'is_available',
            'skills',
            'pay_rate',
            'current_project_ids',
            'updated_at',
        ]
        read_only_fields = ['id', 'current_project_ids', 'updated_at']


class RoleChangeSerializer(serializers.Serializer):
    """
    Serializer for changing user roles.
    
    Validates role change permissions.
    """
    user_id = serializers.IntegerField()
    new_role = serializers.ChoiceField(choices=Role.choices)
    project_id = serializers.IntegerField(required=False, allow_null=True)
    
    def validate_user_id(self, value):
        """Validate user exists"""
        if not User.objects.filter(id=value).exists():
            raise serializers.ValidationError("User does not exist.")
        return value
    
    def validate_new_role(self, value):
        """Validate role exists"""
        valid_roles = [role[0] for role in Role.choices]
        if value not in valid_roles:
            raise serializers.ValidationError(
                f"Invalid role. Valid options: {', '.join(valid_roles)}"
            )
        return value


class BulkUserUploadSerializer(serializers.Serializer):
    """
    Serializer for bulk user upload via CSV.
    
    Validates CSV file format and content.
    """
    file = serializers.FileField(
        help_text='CSV file with columns: name,email,role,skills,pay_rate,rate_type,availability,phone,location'
    )
    send_invitations = serializers.BooleanField(
        default=True,
        help_text='Send email invitations to new users'
    )
    
    def validate_file(self, value):
        """Validate CSV file"""
        if not value.name.endswith('.csv'):
            raise serializers.ValidationError("Only CSV files are allowed.")
        
        # Check file size (max 5MB)
        if value.size > 5 * 1024 * 1024:
            raise serializers.ValidationError("File size must be less than 5MB.")
        
        return value
    
    def parse_csv(self):
        """
        Parse CSV file and return list of user dictionaries.
        
        Returns:
            tuple: (success_rows, error_rows, duplicates)
        """
        import csv
        import io
        
        file = self.validated_data['file']
        decoded_file = file.read().decode('utf-8')
        io_string = io.StringIO(decoded_file)
        
        reader = csv.DictReader(io_string)
        
        success_rows = []
        error_rows = []
        duplicates = []
        
        required_columns = ['email', 'role']
        expected_columns = ['name', 'email', 'role', 'skills', 'pay_rate', 'rate_type', 'availability', 'phone', 'location']
        
        row_num = 0
        for row in reader:
            row_num += 1
            
            # Validate required columns
            missing_columns = [col for col in required_columns if col not in row]
            if missing_columns:
                error_rows.append({
                    'row': row_num,
                    'data': row,
                    'error': f"Missing required columns: {', '.join(missing_columns)}"
                })
                continue
            
            # Check for duplicate email
            email = row['email'].strip()
            if User.objects.filter(email=email).exists():
                duplicates.append({
                    'row': row_num,
                    'email': email,
                    'error': 'User with this email already exists'
                })
                continue
            
            # Validate role
            valid_roles = [role[0] for role in Role.choices]
            if row['role'] not in valid_roles:
                error_rows.append({
                    'row': row_num,
                    'data': row,
                    'error': f"Invalid role. Valid options: {', '.join(valid_roles)}"
                })
                continue
            
            # Parse skills (comma-separated)
            skills = []
            if 'skills' in row and row['skills']:
                skills = [s.strip() for s in row['skills'].split(',') if s.strip()]
            
            # Build user data
            user_data = {
                'row': row_num,
                'username': email.split('@')[0] if email else f'user_{row_num}',
                'email': email,
                'password': User.objects.make_random_password(),
                'first_name': row.get('name', '').split(' ')[0] if row.get('name') else '',
                'last_name': ' '.join(row.get('name', '').split(' ')[1:]) if row.get('name') else '',
                'role': row['role'],
                'skills': skills,
                'pay_rate': float(row['pay_rate']) if row.get('pay_rate') else None,
                'rate_type': row.get('rate_type', 'hourly'),
                'availability': row.get('availability', 'full-time'),
                'phone': row.get('phone', ''),
                'location': row.get('location', ''),
                'notes': '',
            }
            
            success_rows.append(user_data)
        
        return success_rows, error_rows, duplicates