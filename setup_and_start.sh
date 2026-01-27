#!/bin/bash

# Label Studio RBAC System - Quick Setup Script
# This script automates the setup process for the RBAC system

set -e  # Exit on error

echo "=========================================="
echo "Label Studio RBAC System - Quick Setup"
echo "=========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Function to print colored output
print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}→ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

# Check if in correct directory
if [ ! -f "pyproject.toml" ] || [ ! -d "label_studio" ]; then
    print_error "Please run this script from the label-studio root directory"
    exit 1
fi

# Step 1: Install Python dependencies
print_info "Step 1: Installing Python dependencies..."
cd label_studio
poetry install

# Install LiDAR packages using pip (avoids Poetry format issues)
print_info "Installing LiDAR packages..."
poetry run pip install open3d laspy
print_success "Python dependencies installed"

# Step 2: Install frontend dependencies
print_info "Step 2: Installing frontend dependencies..."
cd ../web
yarn install --silent
yarn add three --silent
print_success "Frontend dependencies installed"

# Step 3: Apply migrations
print_info "Step 3: Applying database migrations..."
cd ../label_studio
python manage.py migrate core 0004 --no-input
python manage.py migrate core 0005 --no-input
python manage.py migrate core 0006 --no-input
print_success "Database migrations applied"

# Step 4: Ask if user wants to create superuser
echo ""
read -p "Do you want to create a superuser now? (y/n) " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    print_info "Step 4: Creating superuser..."
    python manage.py createsuperuser
    print_success "Superuser created"
else
    print_info "Skipping superuser creation. You can create one later with: python manage.py createsuperuser"
fi

# Step 5: Ask if user wants to create test users
echo ""
read -p "Do you want to create test users (PM, TL, Annotator) now? (y/n) " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    print_info "Step 5: Creating test users..."
    
    # Create a temporary Python script to run
    cat > /tmp/create_test_users.py << 'EOF'
import sys
import django
sys.path.insert(0, '/home/prasanna/work/label-studio/label_studio')
django.setup()

from django.contrib.auth import get_user_model
from label_studio.core.models.rbac import Role, FreePool

User = get_user_model()

# Create roles
admin_role, _ = Role.objects.get_or_create(name='admin', defaults={'description': 'Full platform control'})
pm_role, _ = Role.objects.get_or_create(name='project_manager', defaults={'description': 'Final approval, team management'})
tl_role, _ = Role.objects.get_or_create(name='team_lead', defaults={'description': 'First review stage'})
annotator_role, _ = Role.objects.get_or_create(name='annotator', defaults={'description': 'Task annotation only'})

# Create Project Manager
try:
    pm_user = User.objects.create_user(username='project_manager', email='pm@example.com', password='pm123', first_name='Jane', last_name='Smith')
    pm_user.role = pm_role
    pm_user.skills = ['LiDAR', '3D Annotation']
    pm_user.pay_rate = 35.0
    pm_user.rate_type = 'hourly'
    pm_user.availability = 'full-time'
    pm_user.phone = '+1234567890'
    pm_user.location = 'USA'
    pm_user.save()
    FreePool.objects.create(user=pm_user, is_available=True, skills=pm_user.skills, pay_rate=pm_user.pay_rate)
    print("✓ Created Project Manager: project_manager / pm123")
except Exception as e:
    print(f"  PM already exists or error: {e}")

# Create Team Lead
try:
    tl_user = User.objects.create_user(username='team_lead', email='tl@example.com', password='tl123', first_name='Bob', last_name='Johnson')
    tl_user.role = tl_role
    tl_user.skills = ['LiDAR', 'Segmentation']
    tl_user.pay_rate = 25.0
    tl_user.rate_type = 'hourly'
    tl_user.availability = 'part-time'
    tl_user.phone = '+0987654321'
    tl_user.location = 'India'
    tl_user.save()
    FreePool.objects.create(user=tl_user, is_available=True, skills=tl_user.skills, pay_rate=tl_user.pay_rate)
    print("✓ Created Team Lead: team_lead / tl123")
except Exception as e:
    print(f"  TL already exists or error: {e}")

# Create Annotator
try:
    annotator_user = User.objects.create_user(username='annotator', email='annotator@example.com', password='annotator123', first_name='John', last_name='Doe')
    annotator_user.role = annotator_role
    annotator_user.skills = ['LiDAR', 'Tracking']
    annotator_user.pay_rate = 15.0
    annotator_user.rate_type = 'hourly'
    annotator_user.availability = 'freelance'
    annotator_user.phone = '+1555555555'
    annotator_user.location = 'Canada'
    annotator_user.save()
    FreePool.objects.create(user=annotator_user, is_available=True, skills=annotator_user.skills, pay_rate=annotator_user.pay_rate)
    print("✓ Created Annotator: annotator / annotator123")
except Exception as e:
    print(f"  Annotator already exists or error: {e}")

print("\nAll test users created successfully!")
print("Users added to free pool.")
EOF

    python /tmp/create_test_users.py
    rm /tmp/create_test_users.py
    print_success "Test users created"
else
    print_info "Skipping test user creation. You can create them later using Django shell."
fi

# Step 6: Ask if user wants to start services
echo ""
echo "=========================================="
print_info "Setup complete!"
echo "=========================================="
echo ""
echo "You can now start the services manually:"
echo ""
echo -e "${GREEN}Terminal 1 (Backend):${NC}"
echo "  cd label_studio"
echo "  python manage.py runserver"
echo ""
echo -e "${GREEN}Terminal 2 (Frontend):${NC}"
echo "  cd web"
echo "  yarn start"
echo ""
echo "Or use the start_services.sh script to start both at once."
echo ""
echo -e "${YELLOW}Documentation:${NC}"
echo "  - STARTUP_GUIDE.md - Complete setup and testing guide"
echo "  - IMPLEMENTATION_DEPLOYMENT_GUIDE.md - Deployment instructions"
echo "  - RBAC_IMPLEMENTATION_SUMMARY.md - RBAC feature details"
echo ""

read -p "Do you want to start the services now? (y/n) " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    ./start_services.sh
fi