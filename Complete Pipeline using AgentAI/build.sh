#!/bin/bash

# Multi-Agent Code Analyzer - Build Script
# Production build and deployment automation

set -e  # Exit on any error

echo "🚀 Building Multi-Agent Code Analyzer for Production..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if docker-compose is installed
if ! command -v docker-compose &> /dev/null; then
    print_error "Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Create necessary directories
print_status "Creating necessary directories..."
mkdir -p data logs ssl

# Check if .env file exists
if [ ! -f .env ]; then
    print_warning ".env file not found. Creating template..."
    cat > .env << EOF
# ── LLM Provider (pick one) ───────────────────────────────────────────────────
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
LLM_PROVIDER=groq

# OpenAI (commented out - uncomment to use instead)
# OPENAI_API_KEY=your_openai_key_here
# OPENAI_MODEL=gpt-4o-mini

# ── GitHub (optional) ────────────────────────────────────────────────────────
GITHUB_TOKEN=your_github_token_here

# ── App Settings ──────────────────────────────────────────────────────────────
APP_HOST=0.0.0.0
APP_PORT=8000
DB_PATH=/app/data/agentops.db
EOF
    print_warning "Please update .env file with your API keys before running the application."
fi

# Build Docker image
print_status "Building Docker image..."
docker build -t multi-agent-code-analyzer:latest .

# Build with docker-compose (for development)
print_status "Building with Docker Compose..."
docker-compose build

print_status "✅ Build completed successfully!"
echo ""
echo "🎯 Next steps:"
echo "1. Update .env file with your API keys"
echo "2. Run 'docker-compose up -d' to start the application"
echo "3. Access the application at http://localhost:8000"
echo ""
echo "📚 For production deployment with SSL:"
echo "1. Run 'docker-compose --profile production up -d'"
echo "2. Place SSL certificates in ./ssl directory"
echo "3. Configure nginx.conf for your domain"
