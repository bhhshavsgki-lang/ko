#!/bin/bash

# Default port
PORT=8080

echo "Starting GitHub Proxy Tool..."
echo "--------------------------------"

# Check if python3 is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: python3 is not installed."
    exit 1
fi

# Ask for configuration
read -p "Enter port [8080]: " input_port
if [ ! -z "$input_port" ]; then
    PORT=$input_port
fi

read -p "Enter username (leave empty for no auth): " USERNAME
if [ ! -z "$USERNAME" ]; then
    read -s -p "Enter password: " PASSWORD
    echo ""
fi

echo "--------------------------------"
echo "Starting proxy on port $PORT..."
if [ ! -z "$USERNAME" ]; then
    echo "Authentication enabled for user: $USERNAME"
    python3 proxy.py --port "$PORT" --username "$USERNAME" --password "$PASSWORD"
else
    echo "Authentication disabled."
    python3 proxy.py --port "$PORT"
fi
