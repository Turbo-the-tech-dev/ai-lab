#!/bin/bash
# DEATHSTAR CLI – Electrician Marketplace Command
# Presentation Layer: Wrapper for Electrician Prompt Validator
#
# Usage: deathstar marketplace [options]
# Commands:
#   deathstar marketplace --validate <file>
#   deathstar marketplace --status
#   deathstar electrician --validate <file>

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

# Script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE_DIR="$(dirname "$(dirname "$(dirname "$SCRIPT_DIR")")")"

# Ensure Python path includes ai-lab
export PYTHONPATH="$BASE_DIR:$PYTHONPATH"

# Python interpreter
PYTHON="${PYTHON:-python3}"

# Validator path
VALIDATOR="$BASE_DIR/service/drm/validator.py"

show_marketplace_help() {
    echo -e "${BLUE}╔═══════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║   DEATHSTAR Electrician Marketplace                   ║${NC}"
    echo -e "${BLUE}╚═══════════════════════════════════════════════════════╝${NC}"
    echo ""
    echo "Usage: deathstar marketplace [options]"
    echo ""
    echo "Options:"
    echo "  --validate <file>  Validate prompts JSON file"
    echo "  --status           Show validator circuit breaker status"
    echo "  --list             List available prompt products"
    echo "  --help             Show this help message"
    echo ""
    echo "Examples:"
    echo "  deathstar marketplace --validate data/lore/electrical-safety/example_products.json"
    echo "  deathstar marketplace --status"
    echo "  deathstar marketplace --list"
    echo ""
}

cmd_marketplace() {
    if [[ "$1" == "--validate" ]]; then
        if [[ -z "$2" ]]; then
            echo -e "${RED}Error: Missing file path${NC}"
            echo "Usage: deathstar marketplace --validate <file>"
            exit 1
        fi
        
        echo -e "${CYAN}Validating Electrician Prompt Products...${NC}"
        echo ""
        
        $PYTHON "$VALIDATOR" "$2"
        
    elif [[ "$1" == "--status" ]]; then
        echo -e "${CYAN}Validator Circuit Breaker Status:${NC}"
        $PYTHON "$VALIDATOR" --status
        
    elif [[ "$1" == "--list" ]]; then
        echo -e "${BLUE}╔═══════════════════════════════════════════════════════╗${NC}"
        echo -e "${BLUE}║   Electrician Prompt Products                         ║${NC}"
        echo -e "${BLUE}╚═══════════════════════════════════════════════════════╝${NC}"
        echo ""
        
        LORE_DIR="$BASE_DIR/data/lore/electrical-safety"
        
        if [[ -d "$LORE_DIR" ]]; then
            for file in "$LORE_DIR"/*.json; do
                if [[ -f "$file" ]]; then
                    count=$($PYTHON -c "import json; print(len(json.load(open('$file'))))" 2>/dev/null || echo "?")
                    echo -e "${GREEN}✓${NC} $(basename "$file"): $count products"
                fi
            done
        else
            echo -e "${YELLOW}⚠${NC} No electrical safety prompts found"
        fi
        
    elif [[ "$1" == "--help" || "$1" == "-h" ]]; then
        show_marketplace_help
        
    else
        echo -e "${RED}Unknown option: $1${NC}"
        show_marketplace_help
        exit 1
    fi
}

# Alias: deathstar electrician
cmd_electrician() {
    echo -e "${YELLOW}╔═══════════════════════════════════════════════════════╗${NC}"
    echo -e "${YELLOW}║   ╬ ELECTRICIAN COMMAND ╬                             ║${NC}"
    echo -e "${YELLOW}╚═══════════════════════════════════════════════════════╝${NC}"
    echo ""
    
    # Pass through to marketplace
    cmd_marketplace "$@"
}

# Main
case "${1:-help}" in
    --validate|--status|--list)
        cmd_marketplace "$@"
        ;;
    electrician)
        shift
        cmd_electrician "$@"
        ;;
    --help|-h|help)
        show_marketplace_help
        ;;
    *)
        echo -e "${RED}Unknown option: $1${NC}"
        show_marketplace_help
        exit 1
        ;;
esac
