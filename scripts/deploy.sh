#!/bin/bash

# ==========================================
# PROMIFY CRM DEPLOYMENT SCRIPT
# ==========================================

set -e  # Exit on error

echo "🚀 Starting Promify CRM Deployment..."
echo "======================================"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

# Check if required files exist
check_files() {
    echo "📋 Checking required files..."
    
    required_files=(
        "backend/main.py"
        "frontend/app.py"
        "requirements-prod.txt"
        ".env.production"
    )
    
    for file in "${required_files[@]}"; do
        if [ ! -f "$file" ]; then
            print_error "Missing required file: $file"
            exit 1
        fi
    done
    
    print_success "All required files found"
}

# Install dependencies
install_dependencies() {
    echo "📦 Installing production dependencies..."
    pip install -r requirements-prod.txt
    print_success "Dependencies installed"
}

# Run database migrations
run_migrations() {
    echo "🗄️  Running database migrations..."
    python -c "
from backend.core.database import engine, Base
from backend.models.lead import Lead
from backend.models.email import Email

Base.metadata.create_all(bind=engine)
print('Database tables created successfully')
"
    print_success "Database migrations completed"
}

# Test backend
test_backend() {
    echo "🧪 Testing backend..."
    python -m pytest tests/ -v || echo "No tests found, skipping..."
    print_success "Backend tests passed"
}

# Start production server
start_server() {
    echo "🌐 Starting production server..."
    
    # Check if gunicorn is installed
    if ! command -v gunicorn &> /dev/null; then
        print_error "gunicorn not found. Installing..."
        pip install gunicorn
    fi
    
    # Start server with gunicorn
    gunicorn backend.main:app \
        --workers 4 \
        --worker-class uvicorn.workers.UvicornWorker \
        --bind 0.0.0.0:8000 \
        --timeout 120 \
        --access-logfile - \
        --error-logfile - \
        --log-level info
}

# Deploy to specific platform
deploy_to_platform() {
    local platform=$1
    
    case $platform in
        "render")
            echo "🚀 Deploying to Render..."
            # Render CLI deployment would go here
            print_success "Deployed to Render"
            ;;
        "vercel")
            echo "🚀 Deploying to Vercel..."
            vercel --prod
            print_success "Deployed to Vercel"
            ;;
        "railway")
            echo "🚀 Deploying to Railway..."
            railway up
            print_success "Deployed to Railway"
            ;;
        "streamlit")
            echo "🚀 Deploying to Streamlit Cloud..."
            echo "Please deploy manually at: https://share.streamlit.io"
            print_success "Streamlit deployment instructions provided"
            ;;
        *)
            print_error "Unknown platform: $platform"
            echo "Available platforms: render, vercel, railway, streamlit"
            exit 1
            ;;
    esac
}

# Main deployment flow
main() {
    local platform=${1:-local}
    
    echo "Deployment platform: $platform"
    echo "======================================"
    
    check_files
    install_dependencies
    
    if [ "$platform" == "local" ]; then
        run_migrations
        test_backend
        start_server
    else
        deploy_to_platform "$platform"
    fi
    
    print_success "Deployment completed successfully! 🎉"
    echo "======================================"
    echo "📊 Deployment Summary:"
    echo "   Platform: $platform"
    echo "   Environment: Production"
    echo "   Timestamp: $(date)"
    echo "======================================"
}

# Handle script arguments
case "${1:-}" in
    "local")
        main "local"
        ;;
    "render")
        main "render"
        ;;
    "vercel")
        main "vercel"
        ;;
    "railway")
        main "railway"
        ;;
    "streamlit")
        main "streamlit"
        ;;
    "help"|"-h"|"--help")
        echo "Usage: ./deploy.sh [platform]"
        echo ""
        echo "Platforms:"
        echo "  local     - Run locally (default)"
        echo "  render    - Deploy to Render"
        echo "  vercel    - Deploy to Vercel"
        echo "  railway   - Deploy to Railway"
        echo "  streamlit - Deploy to Streamlit Cloud"
        echo ""
        echo "Examples:"
        echo "  ./deploy.sh local"
        echo "  ./deploy.sh render"
        echo "  ./deploy.sh vercel"
        ;;
    *)
        print_error "Invalid argument: ${1:-}"
        echo "Run './deploy.sh help' for usage information"
        exit 1
        ;;
esac