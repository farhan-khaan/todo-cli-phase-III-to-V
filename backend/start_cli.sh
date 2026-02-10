#!/bin/bash
# Quick start script for Task Manager CLI (Linux/Mac)

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Error: Python 3 is not installed${NC}"
    exit 1
fi

# Check if we're in the backend directory
if [ ! -f "cli_app.py" ]; then
    echo -e "${RED}Error: Please run this script from the backend directory${NC}"
    exit 1
fi

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}Warning: .env file not found. Creating from example...${NC}"
    if [ -f ".env.example" ]; then
        cp ".env.example" ".env"
        echo -e "${YELLOW}Please edit .env file with your database configuration${NC}"
        exit 1
    else
        echo -e "${RED}Error: .env.example not found${NC}"
        exit 1
    fi
fi

# Check if dependencies are installed
echo -e "${CYAN}Checking dependencies...${NC}"
if ! python3 -c "import rich" 2>/dev/null; then
    echo -e "${YELLOW}Installing dependencies...${NC}"
    pip3 install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo -e "${RED}Error: Failed to install dependencies${NC}"
        exit 1
    fi
fi

# Run the CLI
echo -e "${GREEN}Starting Task Manager CLI...${NC}"
echo ""

if [ $# -eq 0 ]; then
    # Interactive mode
    python3 cli_app.py
else
    # Command mode
    python3 cli_app.py "$@"
fi
