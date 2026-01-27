#!/bin/bash

# Label Studio RBAC System - Stop Services Script
# This script stops both backend and frontend servers

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}→ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

echo "=========================================="
echo "Label Studio RBAC System"
echo "Stopping Services"
echo "=========================================="
echo ""

# Stop Backend
if pgrep -f "python manage.py runserver" > /dev/null; then
    print_info "Stopping backend server..."
    pkill -f "python manage.py runserver"
    sleep 1
    if ! pgrep -f "python manage.py runserver" > /dev/null; then
        print_success "Backend stopped"
    else
        print_error "Failed to stop backend (try: pkill -9 -f 'python manage.py runserver')"
    fi
else
    print_info "Backend is not running"
fi

# Stop Frontend
if pgrep -f "yarn start" > /dev/null; then
    print_info "Stopping frontend server..."
    pkill -f "yarn start"
    sleep 1
    if ! pgrep -f "yarn start" > /dev/null; then
        print_success "Frontend stopped"
    else
        print_error "Failed to stop frontend (try: pkill -9 -f 'yarn start')"
    fi
else
    print_info "Frontend is not running"
fi

# Also kill Node.js processes that might be running
if pgrep -f "node.*3000" > /dev/null; then
    print_info "Stopping node process on port 3000..."
    pkill -f "node.*3000"
    sleep 1
    if ! pgrep -f "node.*3000" > /dev/null; then
        print_success "Node process stopped"
    fi
fi

echo ""
echo "=========================================="
print_success "All services stopped"
echo "=========================================="
echo ""
print_info "To start services again, run: ./start_services.sh"
echo ""