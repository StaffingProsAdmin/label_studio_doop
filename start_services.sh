#!/bin/bash

# Label Studio RBAC System - Start Services Script
# This script starts both backend and frontend servers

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
echo "Starting Services"
echo "=========================================="
echo ""

# Function to cleanup on exit
cleanup() {
    echo ""
    print_info "Stopping services..."
    
    # Kill backend
    pkill -f "python manage.py runserver" 2>/dev/null && print_success "Backend stopped" || true
    
    # Kill frontend
    pkill -f "yarn start" 2>/dev/null && print_success "Frontend stopped" || true
    
    echo ""
    print_success "All services stopped"
    exit 0
}

# Trap SIGINT and SIGTERM
trap cleanup SIGINT SIGTERM

# Check if services are already running
if pgrep -f "python manage.py runserver" > /dev/null; then
    print_error "Backend is already running!"
    print_info "Stop it first with: pkill -f 'python manage.py runserver'"
    exit 1
fi

if pgrep -f "yarn start" > /dev/null; then
    print_error "Frontend is already running!"
    print_info "Stop it first with: pkill -f 'yarn start'"
    exit 1
fi

# Start Backend
print_info "Starting backend server..."
cd label_studio
python manage.py runserver > /tmp/label_studio_backend.log 2>&1 &
BACKEND_PID=$!
sleep 3

# Check if backend started
if ps -p $BACKEND_PID > /dev/null; then
    print_success "Backend started (PID: $BACKEND_PID)"
    print_success "Backend URL: http://localhost:8000"
    echo ""
    echo "Backend log: /tmp/label_studio_backend.log"
else
    print_error "Backend failed to start!"
    echo "Check logs: tail /tmp/label_studio_backend.log"
    exit 1
fi

# Start Frontend
print_info "Starting frontend server..."
cd ../web
yarn start > /tmp/label_studio_frontend.log 2>&1 &
FRONTEND_PID=$!
sleep 3

# Check if frontend started
if ps -p $FRONTEND_PID > /dev/null; then
    print_success "Frontend started (PID: $FRONTEND_PID)"
    print_success "Frontend URL: http://localhost:3000"
    echo ""
    echo "Frontend log: /tmp/label_studio_frontend.log"
else
    print_error "Frontend failed to start!"
    echo "Check logs: tail /tmp/label_studio_frontend.log"
    cleanup
    exit 1
fi

echo ""
echo "=========================================="
print_success "All services started successfully!"
echo "=========================================="
echo ""
echo -e "${GREEN}Services:${NC}"
echo "  • Backend:  http://localhost:8000"
echo "  • Frontend: http://localhost:3000"
echo ""
echo -e "${YELLOW}Test Users:${NC}"
echo "  • Admin:           admin / admin123"
echo "  • Project Manager: project_manager / pm123"
echo "  • Team Lead:       team_lead / tl123"
echo "  • Annotator:       annotator / annotator123"
echo ""
echo -e "${YELLOW}Logs:${NC}"
echo "  • Backend:  tail -f /tmp/label_studio_backend.log"
echo "  • Frontend: tail -f /tmp/label_studio_frontend.log"
echo ""
echo -e "${YELLOW}To stop services:${NC}"
echo "  • Press Ctrl+C or run: ./stop_services.sh"
echo ""
echo -e "${GREEN}Ready for testing!${NC}"
echo ""

# Wait for services (keep script running)
wait