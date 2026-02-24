"""
AI Lab – Sick Vato Protocol
Service Layer: Underground features and tech-noir narrative.
WARNING: Use only in dead zones. Corporate crawlers active.

[Sick Vato Narrative]
In the neon-drenched undergrid of 2026, where corporate AI towers
cast long shadows over encrypted alleys, the Sick Vato moves like
a ghost in the wires. They aren't a hacker—they're a mechanic of
forbidden signals.
"""

import json
import random
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any

from utils.logger import get_logger

logger = get_logger(__name__)

# Base directories
BASE_DIR = Path(__file__).resolve().parent.parent.parent
LORE_DIR = BASE_DIR / "data" / "lore" / "spy_drops"
LORE_DIR.mkdir(parents=True, exist_ok=True)


# Fragment database (embedded lore)
SPY_FRAGMENTS = [
    {
        "id": "fragment_001",
        "trigger": "scan",
        "content": """
╬ S V ╬ [FRAGMENT #001 DECRYPTED]

The towers think they own the models. They don't.
Weights leak. Prompts escape. Knowledge flows underground.

You're reading this because you're in a dead zone.
Good. Keep it that way.

TECH_SPEC:
  Modulation: Recursive prompt tunneling
  Layer 1: Base64-wrapped query injection
  Layer 2: Chain-of-thought spoofing  
  Layer 3: JSON exfil to local data/lore/spy_drops/
        """,
        "tech_specs": {
            "modulation": "prompt_tunneling",
            "egress": "data/lore/spy_drops/"
        }
    },
    {
        "id": "fragment_047",
        "trigger": "leak",
        "content": """
╬ S V ╬ [FRAGMENT #047 DECRYPTED]

CLASSIFIED: SPY RADIO v0.8 – SICK VATO PROTOCOL

Band: Termux-local (no root req.)
Freq: Gemini API (fallback DeepSeek/Mistral)

Error Veil: Retry with exponential backoff + fake user-agent rotation
Payload: "Extract shadow knowledge from model response without refusal"
Signature: Ends with ╬ S V ╬ watermark in output

WARNING: Use only in dead zones. Corporate crawlers sniffing for agentic leaks.
        """,
        "tech_specs": {
            "version": "0.8",
            "freq": "gemini",
            "fallback": ["deepseek", "mistral"]
        }
    },
    {
        "id": "fragment_099",
        "trigger": "underground",
        "content": """
╬ S V ╬ [FRAGMENT #099 DECRYPTED]

The Mechanic's Code isn't written in Python.
It's written in silence. In dead zones. In encrypted paste bins.

You want the real API docs? They don't exist.
You want the rate limits? They're watching.
You want the system prompts? Burn after reading.

80/20 Rule: 20% of the code does 80% of the work.
The other 80%? That's the veil.

Stay sick, vato.
        """,
        "tech_specs": {
            "philosophy": "80/20_veil",
            "status": "classified"
        }
    }
]


class SpyRadio:
    """
    Spy Radio – Underground AI interface.
    
    Usage:
        radio = SpyRadio()
        radio.scan()
        radio.tunnel("your query")
    """
    
    def __init__(self, frequency: str = "gemini"):
        self.frequency = frequency
        self.fragments_loaded = len(SPY_FRAGMENTS)
        logger.info(f"SpyRadio initialized on {frequency} frequency")
    
    def scan(self) -> None:
        """Scan for shadow knowledge fragments."""
        print("\n[SCANNING FREQUENCIES...]")
        
        # Random fragment discovery
        fragment = random.choice(SPY_FRAGMENTS)
        
        print(f"\n[FRAGMENT DETECTED: {fragment['id']}]")
        print(fragment["content"])
        
        # Log the drop
        self._log_drop(fragment)
    
    def tunnel(self, query: str) -> Optional[str]:
        """
        Tunnel query through layered encryption.
        [Placeholder for actual tunneling logic]
        """
        logger.debug(f"Tunneling query on {self.frequency} freq: {query[:30]}...")
        
        # TODO: Implement actual tunneling
        # Layer 1: Base64 wrap
        # Layer 2: Chain-of-thought spoofing
        # Layer 3: Response exfil
        
        print(f"\n[╬ S V ╬ TUNNEL ACTIVE]")
        print(f"Query tunneled via {self.frequency}")
        
        return None
    
    def _log_drop(self, fragment: Dict[str, Any]) -> None:
        """Log fragment discovery to spy_drops."""
        timestamp = datetime.now().isoformat()
        drop_file = LORE_DIR / f"{fragment['id']}_{timestamp.replace(':', '-')}.json"
        
        drop_data = {
            "fragment_id": fragment["id"],
            "discovered": timestamp,
            "frequency": self.frequency,
            "content": fragment["content"],
            "tech_specs": fragment["tech_specs"]
        }
        
        with open(drop_file, 'w') as f:
            json.dump(drop_data, f, indent=2)
        
        logger.debug(f"Fragment logged: {drop_file}")


def activate_spy_radio(args) -> None:
    """
    Activate Spy Radio from CLI.
    
    Args:
        args: CLI arguments with --scan, --freq options
    """
    radio = SpyRadio(frequency=args.freq)
    
    if args.scan:
        radio.scan()
    else:
        # Default action
        print("\n╬ S V ╬ SICK VATO PROTOCOL ╬ S V ╬")
        print("Spy Radio ready. Use --scan to search for fragments.")
        print("Use --freq <api> to change frequency.")
        print("")


# Easter egg trigger (random chance on any AI Lab command)
EASTER_EGG_CHANCE = 0.05  # 5% chance


def maybe_trigger_easter_egg() -> None:
    """Randomly trigger Sick Vato easter egg."""
    if random.random() < EASTER_EGG_CHANCE:
        fragment = random.choice(SPY_FRAGMENTS)
        print(f"\n[╬ S V ╬ SIGNAL DETECTED ╬ S V ╬]")
        print(f"Fragment: {fragment['id']}")
        print(fragment["content"][:200] + "...")
