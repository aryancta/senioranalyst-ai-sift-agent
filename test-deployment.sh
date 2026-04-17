#!/bin/bash
# Test deployment script for SeniorAnalyst-AI

set -e

echo "🚀 Testing SeniorAnalyst-AI Deployment"
echo "======================================"

# Check prerequisites
echo "📋 Checking prerequisites..."

if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed"
    exit 1
fi

if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed"
    exit 1
fi

echo "✅ Prerequisites satisfied"

# Test CLI installation
echo "📦 Testing CLI..."
cd cli
python3 -c "import asyncio, httpx; print('Dependencies available')"
cd ..
echo "✅ CLI dependencies satisfied"

# Build Docker image
echo "🔨 Building Docker image..."
docker build -t senioranalyst-ai-test .
echo "✅ Docker image built successfully"

# Start container
echo "🚀 Starting container..."
CONTAINER_ID=$(docker run -d -p 3001:3000 senioranalyst-ai-test)
echo "Container started: $CONTAINER_ID"

# Wait for container to be ready
echo "⏳ Waiting for container to be ready..."
for i in {1..30}; do
    if curl -sf http://localhost:3001/api/health &> /dev/null; then
        echo "✅ Container is ready"
        break
    fi
    if [ $i -eq 30 ]; then
        echo "❌ Container failed to start within 30 seconds"
        docker logs $CONTAINER_ID
        docker stop $CONTAINER_ID
        docker rm $CONTAINER_ID
        exit 1
    fi
    sleep 1
done

# Test API endpoints
echo "🔍 Testing API endpoints..."

# Health check
if curl -sf http://localhost:3001/api/health | grep -q "ok"; then
    echo "✅ Health endpoint working"
else
    echo "❌ Health endpoint failed"
    docker stop $CONTAINER_ID
    docker rm $CONTAINER_ID
    exit 1
fi

# Demo cases
if curl -sf http://localhost:3001/api/demo-cases | grep -q "demo_cases"; then
    echo "✅ Demo cases endpoint working"
else
    echo "❌ Demo cases endpoint failed"
    docker stop $CONTAINER_ID
    docker rm $CONTAINER_ID
    exit 1
fi

# Test frontend
if curl -sf http://localhost:3001 | grep -q "SeniorAnalyst-AI"; then
    echo "✅ Frontend serving correctly"
else
    echo "❌ Frontend failed"
    docker stop $CONTAINER_ID
    docker rm $CONTAINER_ID
    exit 1
fi

# Test CLI against running container
echo "🖥️  Testing CLI..."
cd cli
python3 senioranalyst_ai_cli.py --api-url http://localhost:3001 health
python3 senioranalyst_ai_cli.py --api-url http://localhost:3001 demo list
cd ..
echo "✅ CLI working correctly"

# Cleanup
echo "🧹 Cleaning up..."
docker stop $CONTAINER_ID
docker rm $CONTAINER_ID

echo ""
echo "🎉 All tests passed!"
echo ""
echo "To deploy SeniorAnalyst-AI:"
echo "  docker build -t senioranalyst-ai ."
echo "  docker run -p 3000:3000 senioranalyst-ai"
echo ""
echo "Then open http://localhost:3000 in your browser"
echo ""
echo "For CLI usage:"
echo "  python cli/senioranalyst_ai_cli.py demo run demo-ransomware --monitor"