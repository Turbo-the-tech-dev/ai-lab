#!/bin/bash
# Imperial Codespaces Mass Deployment Script
# Deploys .devcontainer to all Imperial Arsenal repositories
#
# Usage: ./deploy-codespaces.sh [--repos "repo1 repo2 repo3"]
#
# By order of Lord Vader

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

# Base directories
ARSENAL_DIR="/data/data/com.termux/files/home/[Starship-Fleet]/[root]/[Imperial-Arsenal]"
AI_LAB_DIR="/data/data/com.termux/files/home/ai-lab"

# Master template
MASTER_TEMPLATE="$AI_LAB_DIR/.devcontainer/devcontainer.json"

# Default repos to deploy
DEFAULT_REPOS="ai-lab DEATHSTAR Electrician Electrician-interview prompt-marketplace week-2026-09-nec22082-dweller"

# Parse arguments
REPOS="${1:-$DEFAULT_REPOS}"

show_banner() {
    echo -e "${BLUE}╔═══════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║   IMPERIAL CODESPACES – MASS DEPLOYMENT               ║${NC}"
    echo -e "${BLUE}╚═══════════════════════════════════════════════════════╝${NC}"
    echo ""
}

deploy_to_repo() {
    local repo_name="$1"
    local repo_path=""
    
    echo -e "${CYAN}Deploying to: $repo_name${NC}"
    
    # Find repo path
    if [[ -d "$AI_LAB_DIR" && "$repo_name" == "ai-lab" ]]; then
        repo_path="$AI_LAB_DIR"
    elif [[ -d "$ARSENAL_DIR/$repo_name" ]]; then
        repo_path="$ARSENAL_DIR/$repo_name"
    elif [[ -d "/data/data/com.termux/files/home/$repo_name" ]]; then
        repo_path="/data/data/com.termux/files/home/$repo_name"
    else
        echo -e "${YELLOW}⚠ Repository not found: $repo_name${NC}"
        return 1
    fi
    
    # Create .devcontainer directory
    mkdir -p "$repo_path/.devcontainer"
    
    # Copy or create devcontainer.json
    if [[ -f "$MASTER_TEMPLATE" ]]; then
        cp "$MASTER_TEMPLATE" "$repo_path/.devcontainer/"
        echo -e "${GREEN}✓${NC} Copied master template"
    else
        # Create basic template
        cat > "$repo_path/.devcontainer/devcontainer.json" << 'IMPERIAL'
{
  "name": "Imperial Arsenal Repository",
  "image": "mcr.microsoft.com/devcontainers/python:3.12-bookworm",
  "features": {
    "ghcr.io/devcontainers/features/git:1": {},
    "ghcr.io/devcontainers/features/github-cli:1": {}
  },
  "postCreateCommand": "echo 'The Dark Side is strong with this Codespace... ╬ S V ╬'",
  "customizations": {
    "vscode": {
      "extensions": ["ms-python.python", "github.copilot"]
    }
  }
}
IMPERIAL
        echo -e "${GREEN}✓${NC} Created basic template"
    fi
    
    # Check if git repo
    if [[ -d "$repo_path/.git" ]]; then
        cd "$repo_path"
        
        # Stage and commit
        git add .devcontainer 2>/dev/null || true
        
        if git diff --cached --quiet && [[ -z "$(git status --porcelain .devcontainer 2>/dev/null)" ]]; then
            echo -e "${YELLOW}⚠${NC} No changes to commit"
        else
            git commit -m "feat: Deploy Imperial Codespaces — by order of Lord Vader

- Added .devcontainer/devcontainer.json
- Pre-configured Python 3.12, Git, GitHub CLI
- DEATHSTAR CLI alias ready
- Sick Vato Protocol embedded

╬ S V ╬ Stay sick, vato ╬ S V ╬" || echo -e "${YELLOW}⚠ Commit failed (may need config)${NC}"
            
            echo -e "${GREEN}✓${NC} Committed changes"
        fi
    else
        echo -e "${YELLOW}⚠${NC} Not a git repository, skipping commit"
    fi
    
    echo ""
}

# Main deployment
show_banner

echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}   Deploying Imperial Codespaces to:${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"

for repo in $REPOS; do
    deploy_to_repo "$repo"
done

echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}✓ DEPLOYMENT COMPLETE${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
echo ""
echo "Next steps:"
echo "1. Push changes: git push origin main"
echo "2. Create PR: gh pr create --title 'Deploy Codespaces' --body 'Imperial Codespaces ready'"
echo "3. Enable Codespaces: Settings → Code → Codespaces → Allow all repos"
echo ""
echo -e "${CYAN}The Fleet is now ready for cloud deployment.${NC}"
echo -e "${YELLOW}╬ S V ╬ Stay sick, vato ╬ S V ╬${NC}"
