#!/bin/bash

echo "🚀 Starting LavaTop Python SDK Test Environment"
echo "==============================================="

# Function to check if server is running
check_server() {
    curl -s http://localhost:8080/ > /dev/null 2>&1
    return $?
}

# Function to start mock server
start_server() {
    echo "📡 Starting mock server..."
    cd mock_server
    
    # Install dependencies if needed
    if [ ! -d "venv" ]; then
        echo "🔧 Setting up virtual environment..."
        python3 -m venv venv
        source venv/bin/activate
        pip install -r requirements.txt
    else
        source venv/bin/activate
    fi
    
    # Start server in background
    python server.py &
    SERVER_PID=$!
    
    # Wait for server to start
    echo "⏳ Waiting for server to start..."
    for i in {1..30}; do
        if check_server; then
            echo "✅ Mock server is running (PID: $SERVER_PID)"
            cd ..
            return 0
        fi
        sleep 1
    done
    
    echo "❌ Failed to start mock server"
    return 1
}

# Function to run integration tests
run_tests() {
    echo "🧪 Running integration tests..."
    cd examples
    python integration_tests.py
    TEST_RESULT=$?
    cd ..
    return $TEST_RESULT
}

# Function to cleanup
cleanup() {
    echo "🧹 Cleaning up..."
    if [ ! -z "$SERVER_PID" ]; then
        kill $SERVER_PID 2>/dev/null
        echo "🛑 Mock server stopped"
    fi
}

# Trap cleanup on exit
trap cleanup EXIT

# Main execution
if check_server; then
    echo "📡 Mock server is already running"
else
    start_server
    if [ $? -ne 0 ]; then
        echo "❌ Failed to start mock server"
        exit 1
    fi
fi

# Run tests
run_tests
if [ $? -eq 0 ]; then
    echo ""
    echo "🎉 All tests passed!"
    echo "✅ Python SDK is working correctly"
else
    echo ""
    echo "❌ Some tests failed"
    exit 1
fi
