#!/bin/bash

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}YouTube Subtitle Downloader - Setup Wizard${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}\n"

# Check if Docker is installed
check_docker() {
    if command -v docker &> /dev/null; then
        echo -e "${GREEN}✓ Docker is installed${NC}"
        return 0
    else
        echo -e "${RED}✗ Docker is not installed${NC}"
        return 1
    fi
}

# Check if Docker Compose is installed
check_docker_compose() {
    if command -v docker-compose &> /dev/null; then
        echo -e "${GREEN}✓ Docker Compose is installed${NC}"
        return 0
    else
        echo -e "${RED}✗ Docker Compose is not installed${NC}"
        return 1
    fi
}

# Check if Python is installed
check_python() {
    if command -v python3 &> /dev/null; then
        python_version=$(python3 --version)
        echo -e "${GREEN}✓ Python installed: $python_version${NC}"
        return 0
    else
        echo -e "${RED}✗ Python 3 is not installed${NC}"
        return 1
    fi
}

# Setup local environment
setup_local() {
    echo -e "\n${BLUE}Setting up local environment...${NC}\n"
    
    # Create virtual environment
    if [ ! -d "venv" ]; then
        echo "Creating virtual environment..."
        python3 -m venv venv
        echo -e "${GREEN}✓ Virtual environment created${NC}"
    fi
    
    # Activate virtual environment
    if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
        source venv/Scripts/activate
    else
        source venv/bin/activate
    fi
    
    # Install dependencies
    echo "Installing dependencies..."
    pip install --upgrade pip
    pip install -r requirements.txt
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✓ Dependencies installed${NC}"
        echo -e "\n${YELLOW}To run the application:${NC}"
        echo "1. Activate virtual environment: source venv/bin/activate"
        echo "2. Run: python app.py"
        echo "3. Open: http://localhost:5000"
    fi
}

# Setup Docker
setup_docker() {
    echo -e "\n${BLUE}Setting up Docker environment...${NC}\n"
    
    # Create subtitles directory
    if [ ! -d "subtitles" ]; then
        mkdir -p subtitles
        echo -e "${GREEN}✓ Subtitles directory created${NC}"
    fi
    
    # Build and start Docker containers
    echo "Building Docker image..."
    docker-compose build
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✓ Docker image built successfully${NC}"
        echo -e "\n${YELLOW}To start the application:${NC}"
        echo "Run: docker-compose up"
        echo "Open: http://localhost:5000"
        echo -e "\n${YELLOW}To stop:${NC}"
        echo "Run: docker-compose down"
    fi
}

# Setup production Docker
setup_docker_prod() {
    echo -e "\n${BLUE}Setting up Production Docker environment...${NC}\n"
    
    # Create subtitles directory
    if [ ! -d "subtitles" ]; then
        mkdir -p subtitles
        echo -e "${GREEN}✓ Subtitles directory created${NC}"
    fi
    
    # Build and start production Docker containers
    echo "Building production Docker setup with Nginx..."
    docker-compose -f docker-compose.prod.yml build
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✓ Production setup built successfully${NC}"
        echo -e "\n${YELLOW}To start the application:${NC}"
        echo "Run: docker-compose -f docker-compose.prod.yml up"
        echo "Open: http://localhost (with Nginx reverse proxy)"
        echo -e "\n${YELLOW}To stop:${NC}"
        echo "Run: docker-compose -f docker-compose.prod.yml down"
    fi
}

# Menu
show_menu() {
    echo -e "${YELLOW}Choose setup method:${NC}\n"
    echo "1) Local Installation (Python venv)"
    echo "2) Docker (Basic)"
    echo "3) Docker + Nginx (Production)"
    echo "4) Check System Requirements"
    echo "5) Exit"
    echo ""
    read -p "Enter your choice (1-5): " choice
}

# Check system requirements
check_requirements() {
    echo -e "\n${BLUE}Checking System Requirements...${NC}\n"
    
    check_python
    check_docker
    check_docker_compose
    
    echo ""
    echo -e "${YELLOW}Recommended Requirements:${NC}"
    echo "• RAM: 2GB minimum"
    echo "• Storage: 5GB minimum"
    echo "• Internet: 10+ Mbps"
    echo "• OS: Linux, macOS, or Windows (with Docker)"
}

# Main loop
while true; do
    show_menu
    
    case $choice in
        1)
            if check_python; then
                setup_local
            else
                echo -e "${RED}Please install Python 3 first${NC}"
            fi
            ;;
        2)
            if check_docker && check_docker_compose; then
                setup_docker
            else
                echo -e "${RED}Please install Docker and Docker Compose first${NC}"
                echo "Visit: https://www.docker.com/products/docker-desktop"
            fi
            ;;
        3)
            if check_docker && check_docker_compose; then
                setup_docker_prod
            else
                echo -e "${RED}Please install Docker and Docker Compose first${NC}"
                echo "Visit: https://www.docker.com/products/docker-desktop"
            fi
            ;;
        4)
            check_requirements
            ;;
        5)
            echo -e "\n${GREEN}Thank you for using YouTube Subtitle Downloader!${NC}"
            exit 0
            ;;
        *)
            echo -e "${RED}Invalid choice. Please try again.${NC}"
            ;;
    esac
    
    echo ""
    read -p "Press Enter to continue..."
    clear
done
