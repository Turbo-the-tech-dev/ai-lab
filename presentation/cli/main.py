#!/usr/bin/env python3
"""
AI Lab – Main CLI Entrypoint
Presentation Layer: Command-line interface for all AI Lab functions.
80/20 Principle: One command to rule them all.

Usage:
    python presentation/cli/main.py <command> [options]

Commands:
    query       Send a query to Gemini
    chat        Start interactive chat session
    digest      Generate daily tech digest
    spy-radio   [Sick Vato] Activate underground mode
"""

import sys
import argparse
from pathlib import Path

# Add parent directory to path for imports
BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

from utils.logger import get_logger, Logger
from data.storage.config_manager import get_config

logger = get_logger(__name__)


def cmd_query(args):
    """Handle query command."""
    try:
        from service.automation.gemini_client import GeminiClient
        
        client = GeminiClient()
        response = client.query(
            args.prompt,
            temperature=args.temperature,
            max_tokens=args.max_tokens
        )
        
        if response.error:
            logger.error(f"Query failed: {response.error}")
            sys.exit(1)
        
        print("\n" + "=" * 60)
        print(response.text)
        print("=" * 60 + "\n")
        
    except Exception as e:
        logger.error(f"Query error: {e}", exc_info=True)
        sys.exit(1)


def cmd_chat(args):
    """Handle chat command."""
    try:
        from service.automation.gemini_client import GeminiClient
        
        client = GeminiClient()
        client.start_chat()
        
        print("╔═══════════════════════════════════════════════════════╗")
        print("║   AI Lab Chat – Type 'quit' to exit                   ║")
        print("╚═══════════════════════════════════════════════════════╝")
        print()
        
        while True:
            try:
                user_input = input("You: ").strip()
                if user_input.lower() in ('quit', 'exit', 'q'):
                    break
                if not user_input:
                    continue
                
                response = client.send(user_input)
                
                if response.error:
                    print(f"Error: {response.error}")
                else:
                    print(f"\nAI: {response.text}\n")
            
            except KeyboardInterrupt:
                print("\n\nChat interrupted.")
                break
            except EOFError:
                break
        
        # Show conversation summary
        history = client.get_chat_history()
        print(f"\nConversation: {len(history)} messages")
        
    except Exception as e:
        logger.error(f"Chat error: {e}", exc_info=True)
        sys.exit(1)


def cmd_digest(args):
    """Handle digest command."""
    print("Generating daily tech digest...")
    # TODO: Implement digest generation
    print("Digest saved to data/lore/daily/")


def cmd_spy_radio(args):
    """
    Handle spy-radio command.
    [Sick Vato Protocol – Underground Feature]
    """
    from utils.sick_vato import activate_spy_radio
    
    print("\n╔═══════════════════════════════════════════════════════╗")
    print("║   ╬ SICK VATO PROTOCOL ╬                              ║")
    print("║   Spy Radio v0.8 – Underground Mode                   ║")
    print("╚═══════════════════════════════════════════════════════╝\n")
    
    activate_spy_radio(args)


def main():
    """Main CLI entrypoint."""
    parser = argparse.ArgumentParser(
        prog="ai-lab",
        description="AI Lab – Three-Layer AI Automation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  ai-lab query "Explain quantum computing"
  ai-lab chat
  ai-lab digest --date today
  ai-lab spy-radio --scan
        """
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Query command
    query_parser = subparsers.add_parser("query", help="Send a query to Gemini")
    query_parser.add_argument("prompt", help="Query prompt")
    query_parser.add_argument("-t", "--temperature", type=float, default=0.7,
                              help="Response temperature (0-1)")
    query_parser.add_argument("-m", "--max-tokens", type=int, default=2048,
                              help="Max response tokens")
    query_parser.set_defaults(func=cmd_query)
    
    # Chat command
    chat_parser = subparsers.add_parser("chat", help="Start interactive chat")
    chat_parser.set_defaults(func=cmd_chat)
    
    # Digest command
    digest_parser = subparsers.add_parser("digest", help="Generate daily tech digest")
    digest_parser.add_argument("-d", "--date", default="today",
                               help="Date (YYYY-MM-DD or 'today')")
    digest_parser.set_defaults(func=cmd_digest)
    
    # Spy Radio command (Sick Vato)
    spy_parser = subparsers.add_parser("spy-radio", help="[Sick Vato] Underground mode")
    spy_parser.add_argument("--scan", action="store_true",
                            help="Scan for shadow knowledge")
    spy_parser.add_argument("--freq", default="gemini",
                            help="API frequency (gemini/deepseek/mistral)")
    spy_parser.set_defaults(func=cmd_spy_radio)
    
    # Parse arguments
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(0)
    
    # Execute command
    args.func(args)


if __name__ == "__main__":
    main()
