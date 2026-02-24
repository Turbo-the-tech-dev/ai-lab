#!/bin/bash
# DEATHSTAR CLI – Main Router
# Presentation Layer: Unified command interface for AI Lab
# Integrates with AiLab service layer (Three-Layer Pattern)
#
# Usage: deathstar <command> [options]
# Commands:
#   query <prompt>     – Send query to AI
#   chat              – Interactive chat session
#   digest [date]     – Daily tech digest
#   auto-doc <file>   – Generate documentation
#   status            – Fleet health report
#   spy-radio         – [Sick Vato] Underground mode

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
BASE_DIR="$(dirname "$SCRIPT_DIR")"

# Ensure Python path includes ai-lab
export PYTHONPATH="$BASE_DIR:$PYTHONPATH"

# Python interpreter
PYTHON="${PYTHON:-python3}"

show_usage() {
    echo -e "${BLUE}╔═══════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║   DEATHSTAR CLI – AI Lab Command Center               ║${NC}"
    echo -e "${BLUE}╚═══════════════════════════════════════════════════════╝${NC}"
    echo ""
    echo "Usage: deathstar <command> [options]"
    echo ""
    echo "Commands:"
    echo "  query <prompt>      Send a query to Gemini AI"
    echo "  chat                Start interactive chat session"
    echo "  digest [date]       Generate/view daily tech digest"
    echo "  auto-doc <file>     Auto-generate documentation for a script"
    echo "  status              Show fleet health status"
    echo "  marketplace         Electrician prompt marketplace"
    echo "  electrician         Alias for marketplace"
    echo "  spy-radio           [Sick Vato] Activate underground mode"
    echo "  help                Show this help message"
    echo ""
    echo "Examples:"
    echo "  deathstar query 'Explain the Three-Layer Pattern'"
    echo "  deathstar digest today"
    echo "  deathstar auto-doc service/automation/gemini_client.py"
    echo "  deathstar marketplace --validate data/lore/electrical-safety/example_products.json"
    echo "  deathstar electrician --list"
    echo "  deathstar spy-radio --scan"
    echo ""
}

cmd_query() {
    if [[ -z "$1" ]]; then
        echo -e "${RED}Error: Missing prompt${NC}"
        echo "Usage: deathstar query <prompt>"
        exit 1
    fi
    
    $PYTHON "$BASE_DIR/presentation/cli/main.py" query "$@"
}

cmd_chat() {
    $PYTHON "$BASE_DIR/presentation/cli/main.py" chat
}

cmd_digest() {
    if [[ "$1" == "--setup-cron" ]]; then
        $PYTHON "$BASE_DIR/service/logic/daily_digest.py" --setup-cron
        return
    fi
    
    $PYTHON "$BASE_DIR/service/logic/daily_digest.py" "$@"
}

cmd_auto_doc() {
    if [[ -z "$1" ]]; then
        echo -e "${RED}Error: Missing file path${NC}"
        echo "Usage: deathstar auto-doc <file>"
        exit 1
    fi
    
    $PYTHON "$BASE_DIR/service/logic/auto_doc.py" "$@"
}

cmd_status() {
    echo -e "${BLUE}╔═══════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║   DEATHSTAR Fleet Status                              ║${NC}"
    echo -e "${BLUE}╚═══════════════════════════════════════════════════════╝${NC}"
    echo ""
    
    # Check Python modules
    echo -e "${CYAN}Service Layer:${NC}"
    if $PYTHON -c "from service.automation.gemini_client import GeminiClient" 2>/dev/null; then
        echo -e "  ${GREEN}✓${NC} Gemini Client: OK"
    else
        echo -e "  ${RED}✗${NC} Gemini Client: NOT CONFIGURED"
    fi
    
    if $PYTHON -c "from data.storage.config_manager import get_config" 2>/dev/null; then
        echo -e "  ${GREEN}✓${NC} Config Manager: OK"
    else
        echo -e "  ${RED}✗${NC} Config Manager: NOT CONFIGURED"
    fi
    
    # Check data directories
    echo ""
    echo -e "${CYAN}Data Layer:${NC}"
    for dir in "data/lore/daily" "data/lore/spy_drops" "data/storage/cache" "data/logs/audit"; do
        if [[ -d "$BASE_DIR/$dir" ]]; then
            count=$(find "$BASE_DIR/$dir" -type f 2>/dev/null | wc -l)
            echo -e "  ${GREEN}✓${NC} $dir: $count files"
        else
            echo -e "  ${YELLOW}⚠${NC} $dir: NOT FOUND"
        fi
    done
    
    # Circuit breaker status
    echo ""
    echo -e "${CYAN}Circuit Breaker:${NC}"
    $PYTHON "$BASE_DIR/service/logic/auto_doc.py" --status 2>/dev/null || echo "  Status unavailable"
    
    echo ""
    echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
}

cmd_spy_radio() {
    echo -e "${YELLOW}╔═══════════════════════════════════════════════════════╗${NC}"
    echo -e "${YELLOW}║   ╬ SICK VATO PROTOCOL ╬                              ║${NC}"
    echo -e "${YELLOW}╚═══════════════════════════════════════════════════════╝${NC}"
    echo ""
    
    $PYTHON "$BASE_DIR/presentation/cli/main.py" spy-radio "$@"
}

# Main command router
case "${1:-help}" in
    query)
        shift
        cmd_query "$@"
        ;;
    chat)
        cmd_chat
        ;;
    digest)
        shift
        cmd_digest "$@"
        ;;
    auto-doc)
        shift
        cmd_auto_doc "$@"
        ;;
    status)
        cmd_status
        ;;
    marketplace)
        shift
        $PYTHON "$BASE_DIR/presentation/deathstar/commands/marketplace.sh" "$@"
        ;;
    electrician)
        shift
        $PYTHON "$BASE_DIR/presentation/deathstar/commands/marketplace.sh" "$@"
        ;;
    spy-radio)
        shift
        cmd_spy_radio "$@"
        ;;
    help|--help|-h)
        show_usage
        ;;
    *)
        echo -e "${RED}Unknown command: $1${NC}"
        echo ""
        show_usage
        exit 1
        ;;
esac
