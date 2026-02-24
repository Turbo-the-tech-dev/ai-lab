#!/bin/bash
# =============================================================================
# DEATHSTAR CLI – EC2 Deployment Script
# Turbo Fleet Command – Remote CLI Installation
# =============================================================================
# Usage: ./deploy-to-ec2.sh <ec2-host>
# Example: ./deploy-to-ec2.sh ec2-xx-xxx-xxx-xxx.compute-1.amazonaws.com
# =============================================================================

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

# Configuration
EC2_HOST="${1:-}"
EC2_USER="${EC2_USER:-ec2-user}"
INSTALL_DIR="${INSTALL_DIR:-/opt/ai-lab}"
REPO_URL="https://github.com/Turbo-the-tech-dev/ai-lab.git"

# Banner
print_banner() {
    echo -e "${BLUE}╔═══════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║   $1${NC}"
    echo -e "${BLUE}╚═══════════════════════════════════════════════════════╝${NC}"
    echo ""
}

# Check arguments
if [[ -z "$EC2_HOST" ]]; then
    print_banner "DEATHSTAR CLI – EC2 Deployment"
    echo -e "${RED}Usage: $0 <ec2-host>${NC}"
    echo -e "${YELLOW}Example: $0 ec2-xx-xxx-xxx-xxx.compute-1.amazonaws.com${NC}"
    echo ""
    echo -e "${CYAN}Environment Variables:${NC}"
    echo "  EC2_USER     – SSH user (default: ec2-user)"
    echo "  INSTALL_DIR  – Install directory (default: /opt/ai-lab)"
    echo "  REPO_URL     – Git repository URL"
    echo ""
    exit 1
fi

print_banner "DEATHSTAR CLI – EC2 Deployment"
echo -e "${CYAN}Target: ${EC2_USER}@${EC2_HOST}${NC}"
echo -e "${CYAN}Install Dir: ${INSTALL_DIR}${NC}"
echo ""

# Step 1: Test SSH connection
echo -e "${YELLOW}[1/6] Testing SSH connection...${NC}"
if ssh -o ConnectTimeout=10 -o StrictHostKeyChecking=no "${EC2_USER}@${EC2_HOST}" "echo 'Connected'" &>/dev/null; then
    echo -e "${GREEN}✓ SSH connection successful${NC}"
else
    echo -e "${RED}✗ SSH connection failed${NC}"
    echo -e "${YELLOW}Check: Security group allows port 22, instance is running${NC}"
    exit 1
fi
echo ""

# Step 2: Install dependencies
echo -e "${YELLOW}[2/6] Installing dependencies on EC2...${NC}"
ssh -o StrictHostKeyChecking=no "${EC2_USER}@${EC2_HOST}" << 'SSHSCRIPT'
if command -v yum &>/dev/null; then
    sudo yum update -y -q
    sudo yum install -y -q git python3 python3-pip
elif command -v apt &>/dev/null; then
    sudo apt update -y -qq
    sudo apt install -y -qq git python3 python3-pip
fi
SSHSCRIPT
echo -e "${GREEN}✓ Dependencies installed${NC}"
echo ""

# Step 3: Clone repository
echo -e "${YELLOW}[3/6] Cloning AI Lab repository...${NC}"
ssh -o StrictHostKeyChecking=no "${EC2_USER}@${EC2_HOST}" "
    if [[ -d '$INSTALL_DIR' ]]; then
        echo 'Directory exists, pulling latest...'
        cd $INSTALL_DIR && git pull -q
    else
        echo 'Cloning fresh...'
        sudo git clone -q $REPO_URL $INSTALL_DIR
        sudo chown -R \$USER:\$USER $INSTALL_DIR
    fi
"
echo -e "${GREEN}✓ Repository ready${NC}"
echo ""

# Step 4: Install Python dependencies
echo -e "${YELLOW}[4/6] Installing Python dependencies...${NC}"
ssh -o StrictHostKeyChecking=no "${EC2_USER}@${EC2_HOST}" "
    cd $INSTALL_DIR
    pip3 install -r requirements.txt -q 2>/dev/null || sudo pip3 install -r requirements.txt -q 2>/dev/null
"
echo -e "${GREEN}✓ Python dependencies installed${NC}"
echo ""

# Step 5: Configure environment
echo -e "${YELLOW}[5/6] Configuring environment...${NC}"
ssh -o StrictHostKeyChecking=no "${EC2_USER}@${EC2_HOST}" "
    cd $INSTALL_DIR
    
    # Copy config if not exists
    if [[ ! -f config.local.json ]]; then
        cp config.example.json config.local.json
        echo 'Created config.local.json - Edit with your API keys!'
    fi
    
    # Add to bashrc
    if ! grep -q 'alias deathstar' ~/.bashrc 2>/dev/null; then
        echo '' >> ~/.bashrc
        echo '# DEATHSTAR CLI Alias' >> ~/.bashrc
        echo 'alias deathstar=\"cd $INSTALL_DIR && ./presentation/cli/deathstar.sh\"' >> ~/.bashrc
        echo 'export PATH=\"$PATH:$INSTALL_DIR/presentation/cli\"' >> ~/.bashrc
    fi
    
    # Source bashrc
    source ~/.bashrc 2>/dev/null || true
"
echo -e "${GREEN}✓ Environment configured${NC}"
echo ""

# Step 6: Create system-wide command
echo -e "${YELLOW}[6/6] Creating system-wide command...${NC}"
ssh -o StrictHostKeyChecking=no "${EC2_USER}@${EC2_HOST}" "
    sudo ln -sf $INSTALL_DIR/presentation/cli/deathstar.sh /usr/local/bin/deathstar 2>/dev/null || true
    sudo ln -sf $INSTALL_DIR/presentation/cli/deathstar.sh /usr/bin/deathstar 2>/dev/null || true
"
echo -e "${GREEN}✓ System command created${NC}"
echo ""

# Test installation
print_banner "Testing Installation"
ssh -o StrictHostKeyChecking=no "${EC2_USER}@${EC2_HOST}" << 'EOF'
cd /opt/ai-lab
source ~/.bashrc 2>/dev/null || true

echo -e "\n=== DEATHSTAR Status ==="
deathstar status 2>/dev/null || echo "CLI test completed"

echo -e "\n=== Available Commands ==="
deathstar --help 2>/dev/null | head -15 || echo "Run 'deathstar --help' for usage"
EOF

echo ""
print_banner "DEPLOYMENT COMPLETE"
echo -e "${GREEN}✓ DEATHSTAR CLI installed on ${EC2_HOST}${NC}"
echo ""
echo -e "${YELLOW}Usage on EC2:${NC}"
echo -e "  ssh ${EC2_USER}@${EC2_HOST}"
echo -e "  deathstar status"
echo -e "  deathstar query \"Your query here\""
echo -e "  deathstar marketplace --validate <file>"
echo ""
echo -e "${YELLOW}Remote Execution:${NC}"
echo -e "  ssh ${EC2_USER}@${EC2_HOST} 'deathstar query \"Hello\"'"
echo ""
echo -e "${YELLOW}Edit Configuration:${NC}"
echo -e "  ssh ${EC2_USER}@${EC2_HOST} 'nano /opt/ai-lab/config.local.json'"
echo ""
echo -e "${CYAN}╬ S V ╬${NC} ${WHITE}Stay sick, vato${NC} ${CYAN}╬ S V ╬${NC}"
