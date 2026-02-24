#!/usr/bin/env python3
"""
AI Lab – Daily Tech Digest Generator
Service Layer: Automated AI news aggregation at 08:00 daily.
80/20 Principle: 50 lines automate 1 hour of daily reading.

Usage:
    python daily_digest.py --auto
    deathstar digest --date today
"""

import argparse
import json
import sys
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any

# Add parent directory for imports
BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

from utils.logger import get_logger
from utils.sick_vato import maybe_trigger_easter_egg
from data.storage.config_manager import get_config
from service.automation.gemini_client import GeminiClient

logger = get_logger(__name__)

# Output directories
LORE_DIR = BASE_DIR / "data" / "lore" / "daily"
LORE_DIR.mkdir(parents=True, exist_ok=True)


def generate_digest(
    date: Optional[str] = None,
    topics: Optional[List[str]] = None
) -> Optional[Dict[str, Any]]:
    """
    Generate daily tech digest using AI.
    
    Args:
        date: Date string (YYYY-MM-DD), default today
        topics: List of topics to cover
    
    Returns:
        Digest dictionary or None
    """
    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")
    
    if topics is None:
        topics = [
            "AI model releases",
            "Enterprise AI adoption",
            "Open source AI tools",
            "AI policy and regulation",
            "Hardware advances (GPU/TPU)",
            "Agentic systems",
            "Termux/mobile development"
        ]
    
    logger.info(f"Generating digest for {date}")
    
    # Initialize client
    try:
        client = GeminiClient()
    except Exception as e:
        logger.error(f"Failed to initialize client: {e}")
        return None
    
    # Build prompt
    prompt = f"""Generate a tech news digest for {date}.

Cover these topics:
{chr(10).join(f'- {t}' for t in topics)}

For each item, provide:
- title: Catchy headline
- summary: 2-3 sentence summary
- impact: High/Medium/Low
- relevance: Why this matters to developers

Format as a JSON array with these fields:
[
  {{
    "title": "...",
    "summary": "...",
    "impact": "High|Medium|Low",
    "relevance": "...",
    "category": "AI|Policy|Hardware|Tools"
  }}
]

Return ONLY valid JSON. No markdown, no explanations.
"""
    
    # Query AI
    response = client.query(prompt)
    
    if response.error:
        logger.error(f"API error: {response.error}")
        return None
    
    # Parse JSON response
    try:
        # Try to extract JSON from response
        text = response.text
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0]
        elif "```" in text:
            text = text.split("```")[1].split("```")[0]
        
        digest_items = json.loads(text.strip())
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse JSON: {e}")
        # Fallback: create simple digest
        digest_items = [
            {
                "title": "AI News Digest",
                "summary": response.text[:500] if response.text else "No content available",
                "impact": "Medium",
                "relevance": "Daily AI updates",
                "category": "AI"
            }
        ]
    
    # Build complete digest
    digest = {
        "date": date,
        "generated": datetime.now().isoformat(),
        "topics_covered": topics,
        "item_count": len(digest_items),
        "items": digest_items,
        "sick_vato_triggered": False
    }
    
    # Check for breakthrough mentions (trigger Sick Vato)
    breakthrough_keywords = ["agentic", "autonomous", "breakthrough", "game-changing"]
    for item in digest_items:
        if any(kw in item.get("title", "").lower() for kw in breakthrough_keywords):
            digest["sick_vato_triggered"] = True
            logger.info("Breakthrough detected - Sick Vato Protocol activated")
            break
    
    return digest


def save_digest(digest: Dict[str, Any]) -> Path:
    """
    Save digest to lore directory.
    
    Args:
        digest: Digest dictionary
    
    Returns:
        Path to saved file
    """
    date = digest["date"]
    output_file = LORE_DIR / f"{date}.json"
    
    with open(output_file, 'w') as f:
        json.dump(digest, f, indent=2)
    
    logger.info(f"Digest saved: {output_file}")
    return output_file


def load_digest(date: str) -> Optional[Dict[str, Any]]:
    """
    Load existing digest.
    
    Args:
        date: Date string (YYYY-MM-DD)
    
    Returns:
        Digest dictionary or None
    """
    digest_file = LORE_DIR / f"{date}.json"
    
    if not digest_file.exists():
        return None
    
    with open(digest_file, 'r') as f:
        return json.load(f)


def print_digest(digest: Dict[str, Any]) -> None:
    """Print digest to console."""
    print("\n" + "=" * 60)
    print(f"📰 DAILY TECH DIGEST – {digest['date']}")
    print("=" * 60)
    print(f"Generated: {digest['generated']}")
    print(f"Items: {digest['item_count']}")
    print()
    
    for i, item in enumerate(digest["items"], 1):
        impact_emoji = {"High": "🔴", "Medium": "🟡", "Low": "🟢"}.get(item.get("impact", "Medium"), "🟡")
        print(f"{i}. {impact_emoji} {item.get('title', 'Untitled')}")
        print(f"   {item.get('summary', '')[:200]}...")
        print(f"   Category: {item.get('category', 'N/A')} | Relevance: {item.get('relevance', 'N/A')}")
        print()
    
    if digest.get("sick_vato_triggered"):
        print("\n╬ S V ╬ BREAKTHROUGH DETECTED ╬ S V ╬")
        print("Agentic system advances found in today's digest.")
        print("The underground is watching.")
        maybe_trigger_easter_egg()
    
    print("=" * 60)


def daily_digest_cli(args) -> None:
    """CLI handler for digest command."""
    if args.date == "today":
        date = datetime.now().strftime("%Y-%m-%d")
    elif args.date:
        date = args.date
    else:
        date = datetime.now().strftime("%Y-%m-%d")
    
    # Try to load existing digest
    digest = load_digest(date)
    
    if digest and not args.regenerate:
        print(f"Loaded existing digest for {date}")
        print_digest(digest)
        return
    
    # Generate new digest
    print(f"Generating digest for {date}...")
    digest = generate_digest(date)
    
    if digest is None:
        print("❌ Failed to generate digest")
        sys.exit(1)
    
    # Save digest
    output_file = save_digest(digest)
    print(f"✅ Digest saved: {output_file}")
    
    # Print digest
    print_digest(digest)


def setup_cron() -> None:
    """Generate Termux cron setup script."""
    cron_script = BASE_DIR / "scripts" / "cron" / "daily_digest.sh"
    cron_script.parent.mkdir(parents=True, exist_ok=True)
    
    cron_script.write_text(f"""#!/bin/bash
# Daily Tech Digest – Termux Cron Script
# Runs at 08:00 daily

cd {BASE_DIR}

# Activate virtual environment if exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Generate digest
python service/logic/daily_digest.py --auto

# Optional: Send notification
if command -v termux-notification &> /dev/null; then
    termux-notification --title "Daily Tech Digest" \\
        --content "Today's AI news is ready" \\
        --id digest
fi
""")
    
    cron_script.chmod(0o755)
    print(f"Cron script created: {cron_script}")
    print("\nTo enable daily execution:")
    print("1. Run: crontab -e")
    print("2. Add: 0 8 * * * " + str(cron_script))
    print("3. Save and exit")


def main():
    """CLI entrypoint."""
    parser = argparse.ArgumentParser(description="Daily Tech Digest Generator")
    parser.add_argument(
        "-d", "--date",
        default=None,
        help="Date (YYYY-MM-DD or 'today', default: today)"
    )
    parser.add_argument(
        "-r", "--regenerate",
        action="store_true",
        help="Regenerate even if digest exists"
    )
    parser.add_argument(
        "--auto",
        action="store_true",
        help="Auto mode (no output, just save)"
    )
    parser.add_argument(
        "--setup-cron",
        action="store_true",
        help="Generate Termux cron setup script"
    )
    
    args = parser.parse_args()
    
    if args.setup_cron:
        setup_cron()
        sys.exit(0)
    
    if args.auto:
        # Auto mode: just generate and save
        date = datetime.now().strftime("%Y-%m-%d")
        digest = generate_digest(date)
        if digest:
            save_digest(digest)
            print(f"Digest generated: {date}")
            sys.exit(0)
        else:
            sys.exit(1)
    
    daily_digest_cli(args)


if __name__ == "__main__":
    main()
