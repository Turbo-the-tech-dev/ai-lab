#!/bin/bash
# Imperial Codespaces Mass Deployment
# Creates a Codespace for every repository in the Empire
#
# By order of Lord Vader
#
# Prerequisites:
#   gh auth login --scopes codespace,repo,read:project
#
# Usage: ./imperial-codespaces-all.sh

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}╔═══════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   IMPERIAL CODESPACES – MASS DEPLOYMENT               ║${NC}"
echo -e "${BLUE}╚═══════════════════════════════════════════════════════╝${NC}"
echo ""

# Check authentication
echo -e "${YELLOW}Checking authentication...${NC}"
if ! gh auth status &>/dev/null; then
    echo -e "${RED}❌ Not logged in to GitHub${NC}"
    echo "Run: gh auth login --scopes codespace,repo,read:project"
    exit 1
fi

# Check required scopes
echo -e "${YELLOW}Checking required scopes...${NC}"
SCOPES=$(gh auth status 2>&1 | grep "Token scopes" || echo "")
if [[ ! "$SCOPES" =~ "codespace" ]]; then
    echo -e "${RED}❌ Missing 'codespace' scope${NC}"
    echo "Run: gh auth refresh -s codespace"
    exit 1
fi
if [[ ! "$SCOPES" =~ "read:project" ]]; then
    echo -e "${YELLOW}⚠ Missing 'read:project' scope (project commands will fail)${NC}"
fi

echo -e "${GREEN}✓ Authentication OK${NC}"
echo ""

# Make project public (if scopes allow)
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}   Making Project #1 Public${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"

gh project edit 1 --owner Turbo-the-tech-dev --visibility PUBLIC 2>&1 && \
    echo -e "${GREEN}✓ Project #1 is now PUBLIC${NC}" || \
    echo -e "${YELLOW}⚠ Project edit failed (may need: gh auth refresh -s read:project)${NC}"

echo ""

# Get all repositories
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}   Fetching Imperial Repository List${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"

REPOS=$(gh repo list --limit 1000 --json nameWithOwner -q '.[].nameWithOwner' 2>/dev/null || echo "")

if [[ -z "$REPOS" ]]; then
    echo -e "${RED}❌ No repositories found${NC}"
    exit 1
fi

REPO_COUNT=$(echo "$REPOS" | wc -l)
echo -e "${GREEN}✓ Found $REPO_COUNT repositories${NC}"
echo ""

# Create Codespaces
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}   Summoning Codespaces Across the Empire${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
echo ""

SUCCESS=0
FAILED=0
SKIPPED=0

for repo in $REPOS; do
    REPO_NAME=$(basename "$repo")
    echo -e "${CYAN}[$((SUCCESS + FAILED + SKIPPED + 1))/$REPO_COUNT] Conquering: $repo${NC}"
    
    # Check if .devcontainer exists
    if gh api "/repos/$REPO_NAME/contents/.devcontainer/devcontainer.json" &>/dev/null; then
        echo -e "  ${GREEN}✓${NC} .devcontainer found"
        
        # Create Codespace
        if gh codespace create --repo "$repo" --machine standard --display-name "Imperial-$REPO_NAME" --async 2>/dev/null; then
            echo -e "  ${GREEN}✓${NC} Codespace created (async)"
            ((SUCCESS++))
        else
            echo -e "  ${YELLOW}⚠${NC} Codespace creation failed (quota? existing?)"
            ((FAILED++))
        fi
    else
        echo -e "  ${YELLOW}⚠${NC} No .devcontainer (skipping)"
        ((SKIPPED++))
    fi
    
    echo ""
done

# Summary
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}   DEPLOYMENT SUMMARY${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
echo ""
echo -e "  ${GREEN}✓ Successful:${NC} $SUCCESS"
echo -e "  ${RED}✗ Failed:${NC} $FAILED"
echo -e "  ${YELLOW}⚠ Skipped (no .devcontainer):${NC} $SKIPPED"
echo ""

if [[ $SUCCESS -gt 0 ]]; then
    echo -e "${GREEN}The Force is strong with this deployment.${NC}"
    echo ""
    echo "View your Codespaces:"
    echo "  https://github.com/codespaces"
    echo ""
    echo "List active Codespaces:"
    echo "  gh codespace list"
else
    echo -e "${YELLOW}No Codespaces were created.${NC}"
    echo "Possible reasons:"
    echo "  - Missing .devcontainer in repos"
    echo "  - Codespace quota exceeded"
    echo "  - Existing Codespaces in each repo"
fi

echo ""
echo -e "${BLUE}╬ S V ╬${NC} ${YELLOW}Stay sick, vato${NC} ${BLUE}╬ S V ╬${NC}"
