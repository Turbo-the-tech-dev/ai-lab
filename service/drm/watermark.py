#!/usr/bin/env python3
"""
AI Lab – DRM Watermark System
Service Layer: Zero-width steganography for prompt products.
80/20 Principle: Invisible protection embedded in all outputs.

[Sick Vato Protocol: Triggers on tampering detection]

Usage:
    python watermark.py embed "buyer_id|prompt_id" output.txt
    python watermark.py extract watermarked.txt
"""

import sys
import hashlib
from pathlib import Path
from typing import Optional, Tuple
from datetime import datetime

# Add parent directory for imports
BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

from utils.logger import get_logger
from utils.sick_vato import maybe_trigger_easter_egg

logger = get_logger(__name__)

# Zero-width characters for steganography
ZERO_WIDTH_SPACE = '\u200b'
ZERO_WIDTH_NON_JOINER = '\u200c'
ZERO_WIDTH_JOINER = '\u200d'
WORD_JOINER = '\u2060'

# Binary encoding map
BINARY_MAP = {
    '0': ZERO_WIDTH_SPACE,
    '1': ZERO_WIDTH_NON_JOINER
}

# Reverse map
BINARY_MAP_REVERSE = {v: k for k, v in BINARY_MAP.items()}


def text_to_binary(text: str) -> str:
    """Convert text to binary string."""
    return ''.join(format(ord(char), '08b') for char in text)


def binary_to_text(binary: str) -> str:
    """Convert binary string to text."""
    chars = [binary[i:i+8] for i in range(0, len(binary), 8)]
    result = ""
    for char in chars:
        if len(char) == 8:
            try:
                result += chr(int(char, 2))
            except (ValueError, OverflowError):
                pass
    return result


def embed_watermark(text: str, watermark_data: str) -> str:
    """
    Embed watermark using zero-width steganography.
    
    Args:
        text: Original text content
        watermark_data: Data to embed (buyer_id|prompt_id|timestamp)
    
    Returns:
        Text with invisible watermark
    """
    # Convert watermark to binary
    binary = text_to_binary(watermark_data)
    
    # Convert binary to zero-width characters
    watermark_chars = ''.join(BINARY_MAP.get(bit, '') for bit in binary)
    
    # Add timestamp marker
    timestamp = datetime.now().isoformat()
    marker = f"\u2060[{timestamp}]\u2060"
    
    # Embed at end of text (invisible)
    return text + watermark_chars + marker


def extract_watermark(text: str) -> Optional[str]:
    """
    Extract watermark from text.
    
    Args:
        text: Watermarked text
    
    Returns:
        Extracted watermark data or None
    """
    # Find zero-width characters
    binary = ""
    for char in reversed(text):
        if char in BINARY_MAP_REVERSE:
            binary = BINARY_MAP_REVERSE[char] + binary
        elif char == WORD_JOINER:
            break  # End of watermark
    
    if not binary:
        return None
    
    # Convert binary to text
    watermark = binary_to_text(binary)
    
    # Validate format (should contain |)
    if '|' not in watermark:
        return None
    
    return watermark


def verify_watermark(text: str, expected_buyer_id: str) -> Tuple[bool, str]:
    """
    Verify watermark authenticity.
    
    Args:
        text: Watermarked text
        expected_buyer_id: Expected buyer ID
    
    Returns:
        (is_valid, message)
    """
    watermark = extract_watermark(text)
    
    if watermark is None:
        return False, "No watermark found"
    
    parts = watermark.split('|')
    if len(parts) < 2:
        return False, "Invalid watermark format"
    
    buyer_id = parts[0]
    prompt_id = parts[1] if len(parts) > 1 else "unknown"
    
    if buyer_id != expected_buyer_id:
        # Tampering detected - trigger Sick Vato
        logger.warning(f"Watermark mismatch! Expected {expected_buyer_id}, got {buyer_id}")
        maybe_trigger_easter_egg()
        return False, f"Watermark mismatch: buyer={buyer_id}, prompt={prompt_id}"
    
    return True, f"Valid watermark: buyer={buyer_id}, prompt={prompt_id}"


def calculate_integrity_hash(content: str) -> str:
    """Calculate SHA-256 integrity hash."""
    return hashlib.sha256(content.encode('utf-8')).hexdigest()


def verify_integrity(original_hash: str, current_content: str) -> bool:
    """Verify content integrity against original hash."""
    current_hash = calculate_integrity_hash(current_content)
    
    if original_hash != current_hash:
        # Content tampered - trigger Sick Vato
        logger.warning("Content integrity check failed!")
        maybe_trigger_easter_egg()
        return False
    
    return True


def main():
    """CLI entrypoint."""
    import argparse
    
    parser = argparse.ArgumentParser(description="DRM Watermark System")
    parser.add_argument("command", choices=["embed", "extract", "verify"],
                        help="Command to execute")
    parser.add_argument("input", help="Input file or text")
    parser.add_argument("-o", "--output", help="Output file (for embed)")
    parser.add_argument("-w", "--watermark", help="Watermark data (for embed)")
    parser.add_argument("-b", "--buyer-id", help="Expected buyer ID (for verify)")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    
    args = parser.parse_args()
    
    if args.command == "embed":
        if not args.watermark:
            print("Error: --watermark required for embed command")
            sys.exit(1)
        
        # Read input
        try:
            if Path(args.input).exists():
                content = Path(args.input).read_text()
            else:
                content = args.input
        except Exception as e:
            print(f"Error reading input: {e}")
            sys.exit(1)
        
        # Embed watermark
        watermarked = embed_watermark(content, args.watermark)
        
        # Output
        if args.output:
            Path(args.output).write_text(watermarked)
            print(f"Watermark embedded: {args.output}")
        else:
            print(watermarked)
        
        # Show hash
        print(f"Integrity hash: {calculate_integrity_hash(watermarked)}")
    
    elif args.command == "extract":
        # Read input
        try:
            if Path(args.input).exists():
                content = Path(args.input).read_text()
            else:
                content = args.input
        except Exception as e:
            print(f"Error reading input: {e}")
            sys.exit(1)
        
        # Extract watermark
        watermark = extract_watermark(content)
        
        if watermark:
            print(f"Watermark: {watermark}")
        else:
            print("No watermark found")
            sys.exit(1)
    
    elif args.command == "verify":
        if not args.buyer_id:
            print("Error: --buyer-id required for verify command")
            sys.exit(1)
        
        # Read input
        try:
            if Path(args.input).exists():
                content = Path(args.input).read_text()
            else:
                content = args.input
        except Exception as e:
            print(f"Error reading input: {e}")
            sys.exit(1)
        
        # Verify
        is_valid, message = verify_watermark(content, args.buyer_id)
        
        if is_valid:
            print(f"✅ {message}")
            sys.exit(0)
        else:
            print(f"❌ {message}")
            sys.exit(1)
    
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
