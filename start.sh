#!/bin/bash

# FeynLearn Startup Script
# Activates virtual environment and starts the server

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Activate virtual environment
source "$SCRIPT_DIR/venv/bin/activate"

# Change to backend directory and start server
cd "$SCRIPT_DIR/backend"
feynlearn serve