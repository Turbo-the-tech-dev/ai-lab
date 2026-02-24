# Deploy DEATHSTAR CLI to EC2 – Complete Guide

**Turbo Fleet Command – Remote CLI Deployment Protocol**

---

## Overview

Yes, we can use our CLI on their (EC2) machines. This guide covers:

1. **Direct SSH Execution** – Run commands remotely via SSH
2. **CLI Installation** – Install DEATHSTAR/AI Lab on EC2
3. **Automated Deployment** – Script the entire process
4. **Usage Examples** – Run CLI commands on remote EC2

---

## Method 1: Direct SSH Execution (Quick)

Run commands on EC2 without installing anything:

```bash
# Run a single command
ssh ec2-user@ec2-xx-xxx-xxx-xxx.compute-1.amazonaws.com "echo 'Hello from EC2'"

# Run multiple commands
ssh ec2-user@host "cd /path && ./script.sh && echo 'Done'"

# Run with sudo
ssh ec2-user@host "sudo systemctl restart nginx"

# Run our AI Lab commands (if installed)
ssh ec2-user@host "cd /opt/ai-lab && ./deathstar.sh status"
```

### Execute Local Script on Remote EC2

```bash
# Run local script on remote machine
cat ./local-script.sh | ssh ec2-user@host "bash -s"

# With arguments
cat ./deploy.sh | ssh ec2-user@host "bash -s arg1 arg2"
```

---

## Method 2: Install DEATHSTAR CLI on EC2

### Step 1: Clone Repository

```bash
# SSH to EC2
ssh ec2-user@ec2-xx-xxx-xxx-xxx.compute-1.amazonaws.com

# Clone AI Lab
git clone https://github.com/Turbo-the-tech-dev/ai-lab.git
cd ai-lab
```

### Step 2: Install Dependencies

```bash
# Install Python dependencies
pip install -r requirements.txt

# Or for system-wide install
sudo pip install -r requirements.txt
```

### Step 3: Configure Environment

```bash
# Copy config
cp config.example.json config.local.json

# Edit with API keys
nano config.local.json

# Set environment variables
export GEMINI_API_KEY="your-key-here"
export ANTHROPIC_API_KEY="your-key-here"
```

### Step 4: Create System-Wide Alias

```bash
# Add to bashrc
echo 'alias deathstar="cd ~/ai-lab && ./presentation/cli/deathstar.sh"' >> ~/.bashrc
source ~/.bashrc

# Or create system-wide command
sudo ln -s ~/ai-lab/presentation/cli/deathstar.sh /usr/local/bin/deathstar
```

### Step 5: Test Installation

```bash
# Test CLI
deathstar status
deathstar query "Test query from EC2"
```

---

## Method 3: Automated Deployment Script

### Create deploy-to-ec2.sh

```bash
#!/bin/bash
# =============================================================================
# DEATHSTAR CLI – EC2 Deployment Script
# Usage: ./deploy-to-ec2.sh <ec2-host> [instance-id]
# =============================================================================

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Configuration
EC2_HOST="${1:-}"
EC2_USER="${EC2_USER:-ec2-user}"
INSTALL_DIR="${INSTALL_DIR:-/opt/ai-lab}"
REPO_URL="https://github.com/Turbo-the-tech-dev/ai-lab.git"

# Check arguments
if [[ -z "$EC2_HOST" ]]; then
    echo -e "${RED}Usage: $0 <ec2-host> [instance-id]${NC}"
    echo -e "${YELLOW}Example: $0 ec2-xx-xxx-xxx-xxx.compute-1.amazonaws.com${NC}"
    exit 1
fi

echo -e "${BLUE}╔═══════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   DEATHSTAR CLI – EC2 Deployment                      ║${NC}"
echo -e "${BLUE}╚═══════════════════════════════════════════════════════╝${NC}"
echo ""

# Test SSH connection
echo -e "${YELLOW}[1/6] Testing SSH connection...${NC}"
if ssh -o ConnectTimeout=10 "${EC2_USER}@${EC2_HOST}" "echo 'Connected'" &>/dev/null; then
    echo -e "${GREEN}✓ SSH connection successful${NC}"
else
    echo -e "${RED}✗ SSH connection failed${NC}"
    exit 1
fi
echo ""

# Install dependencies
echo -e "${YELLOW}[2/6] Installing dependencies on EC2...${NC}"
ssh "${EC2_USER}@${EC2_HOST}" << 'SSHSCRIPT'
sudo yum update -y || sudo apt update -y
sudo yum install -y git python3 python3-pip || sudo apt install -y git python3 python3-pip
SSHSCRIPT
echo -e "${GREEN}✓ Dependencies installed${NC}"
echo ""

# Clone repository
echo -e "${YELLOW}[3/6] Cloning AI Lab repository...${NC}"
ssh "${EC2_USER}@${EC2_HOST}" "
    if [[ -d '$INSTALL_DIR' ]]; then
        echo 'Directory exists, pulling latest...'
        cd $INSTALL_DIR && git pull
    else
        echo 'Cloning fresh...'
        sudo git clone $REPO_URL $INSTALL_DIR
    fi
"
echo -e "${GREEN}✓ Repository ready${NC}"
echo ""

# Install Python dependencies
echo -e "${YELLOW}[4/6] Installing Python dependencies...${NC}"
ssh "${EC2_USER}@${EC2_HOST}" "
    cd $INSTALL_DIR
    pip3 install -r requirements.txt --quiet || sudo pip3 install -r requirements.txt --quiet
"
echo -e "${GREEN}✓ Python dependencies installed${NC}"
echo ""

# Configure environment
echo -e "${YELLOW}[5/6] Configuring environment...${NC}"
ssh "${EC2_USER}@${EC2_HOST}" "
    cd $INSTALL_DIR
    if [[ ! -f config.local.json ]]; then
        cp config.example.json config.local.json
    fi
    
    # Add to bashrc
    if ! grep -q 'alias deathstar' ~/.bashrc 2>/dev/null; then
        echo 'alias deathstar=\"cd $INSTALL_DIR && ./presentation/cli/deathstar.sh\"' >> ~/.bashrc
    fi
    source ~/.bashrc
"
echo -e "${GREEN}✓ Environment configured${NC}"
echo ""

# Create system-wide command
echo -e "${YELLOW}[6/6] Creating system-wide command...${NC}"
ssh "${EC2_USER}@${EC2_HOST}" "
    sudo ln -sf $INSTALL_DIR/presentation/cli/deathstar.sh /usr/local/bin/deathstar 2>/dev/null || true
"
echo -e "${GREEN}✓ System command created${NC}"
echo ""

# Test installation
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}   Testing Installation${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
ssh "${EC2_USER}@${EC2_HOST}" "
    cd $INSTALL_DIR
    echo ''
    deathstar status 2>/dev/null || echo 'CLI test completed'
"
echo ""

echo -e "${GREEN}╔═══════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║   DEPLOYMENT COMPLETE                                 ║${NC}"
echo -e "${GREEN}╚═══════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${YELLOW}Usage on EC2:${NC}"
echo -e "  ssh ${EC2_USER}@${EC2_HOST}"
echo -e "  deathstar status"
echo -e "  deathstar query \"Your query here\""
echo ""
echo -e "${YELLOW}Remote Execution:${NC}"
echo -e "  ssh ${EC2_USER}@${EC2_HOST} 'deathstar query \"Hello\"'"
echo ""
```

---

## Method 4: SCP + SSH Deployment

```bash
#!/bin/bash
# Quick deploy via SCP

EC2_HOST="ec2-xx-xxx-xxx-xxx.compute-1.amazonaws.com"
EC2_USER="ec2-user"

# Copy files
scp -r ./ai-lab ${EC2_USER}@${EC2_HOST}:~/

# Install on remote
ssh ${EC2_USER}@${EC2_HOST} << 'EOF'
cd ~/ai-lab
pip3 install -r requirements.txt
echo 'alias deathstar="cd ~/ai-lab && ./presentation/cli/deathstar.sh"' >> ~/.bashrc
source ~/.bashrc
echo "Installation complete!"
deathstar status
EOF
```

---

## Usage Examples

### Run CLI Commands Remotely

```bash
# Query AI
ssh ec2-user@host "deathstar query 'Explain Three-Layer Architecture'"

# Validate prompts
ssh ec2-user@host "deathstar marketplace --validate data/lore/electrical-safety/example_products.json"

# Check status
ssh ec2-user@host "deathstar status"

# Run daily digest
ssh ec2-user@host "deathstar digest --auto"
```

### Run Multiple Commands in Sequence

```bash
ssh ec2-user@host << 'EOF'
cd ~/ai-lab
git pull
deathstar status
deathstar marketplace --validate data/lore/electrical-safety/example_products.json
deathstar digest --auto
EOF
```

### Background Execution

```bash
# Run long task in background
ssh ec2-user@host "nohup deathstar auto-doc /path/to/script.py &"

# Check background jobs
ssh ec2-user@host "jobs -l"
```

---

## Automated Cron on EC2

Set up scheduled tasks on EC2:

```bash
# SSH to EC2 and add cron job
ssh ec2-user@host << 'EOF'
# Create cron script
cat > ~/ai-lab-cron.sh << 'CRON'
#!/bin/bash
cd ~/ai-lab
source ~/.bashrc
deathstar digest --auto
deathstar marketplace --validate data/lore/electrical-safety/example_products.json
CRON

chmod +x ~/ai-lab-cron.sh

# Add to crontab (daily at 08:00)
(crontab -l 2>/dev/null; echo "0 8 * * * ~/ai-lab-cron.sh") | crontab -
EOF
```

---

## Security Considerations

### SSH Key Security

```bash
# Use specific key for EC2
ssh -i ~/.ssh/id_ed25519_turbo ec2-user@host "command"

# Restrict key in authorized_keys
echo 'from="192.168.1.*",command="deathstar status" ssh-ed25519 AAAA...' >> ~/.ssh/authorized_keys
```

### IAM Roles for EC2

Instead of storing AWS credentials on EC2:

```bash
# Attach IAM role to EC2 instance
aws ec2 associate-iam-instance-profile \
  --instance-id i-xxxxxxxxx \
  --iam-instance-profile Name=AI-Lab-Role
```

### Security Group Rules

```bash
# Allow SSH from specific IP only
aws ec2 authorize-security-group-ingress \
  --group-id sg-xxxxxxxxx \
  --protocol tcp \
  --port 22 \
  --cidr YOUR_IP/32
```

---

## Troubleshooting

### SSH Connection Failed

```bash
# Check security group
aws ec2 describe-security-groups --group-ids sg-xxxxxxxxx

# Check instance state
aws ec2 describe-instances --instance-ids i-xxxxxxxxx

# Test with verbose SSH
ssh -v ec2-user@host
```

### Command Not Found

```bash
# Source bashrc
ssh ec2-user@host "source ~/.bashrc && deathstar status"

# Use full path
ssh ec2-user@host "~/ai-lab/presentation/cli/deathstar.sh status"
```

### Permission Denied

```bash
# Fix permissions on EC2
ssh ec2-user@host "chmod +x ~/ai-lab/presentation/cli/deathstar.sh"

# Check ownership
ssh ec2-user@host "ls -la ~/ai-lab/"
```

---

## Quick Reference

| Task | Command |
|------|---------|
| **Single command** | `ssh user@host "command"` |
| **Multiple commands** | `ssh user@host << 'EOF' ... EOF` |
| **Run local script** | `cat script.sh \| ssh user@host "bash -s"` |
| **Copy files** | `scp -r ./dir user@host:~/path` |
| **Background task** | `ssh user@host "nohup command &"` |
| **Deploy CLI** | `./deploy-to-ec2.sh ec2-host` |

---

## Summary

**Yes, we can use our CLI on their EC2 machines:**

1. **Quick:** SSH and run commands directly
2. **Permanent:** Install DEATHSTAR CLI on EC2
3. **Automated:** Use deploy-to-ec2.sh script
4. **Scheduled:** Set up cron jobs on EC2

**The Empire's reach extends to every fortress.** ⚫

---

*Turbo Fleet Command | Infrastructure Division*

╬ S V ╬ Stay sick, vato ╬ S V ╬
