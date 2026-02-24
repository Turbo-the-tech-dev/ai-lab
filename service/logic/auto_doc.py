#!/usr/bin/env python3
"""
AI Lab – Auto-Doc Generator
Service Layer: Recursive documentation generator with circuit-breaker pattern.
80/20 Principle: 100 lines replace 2+ hours of manual writing.

[Sick Vato Protocol: Easter eggs embedded in generated docs]

Usage:
    python auto_doc.py <script_path> --output <docs_dir>
    deathstar auto-doc <script_path>
"""

import argparse
import json
import sys
import time
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
from enum import Enum

# Add parent directory for imports
BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

from utils.logger import get_logger
from data.storage.config_manager import get_config
from service.automation.gemini_client import GeminiClient

logger = get_logger(__name__)


class CircuitState(Enum):
    """Circuit breaker states."""
    CLOSED = "closed"      # Normal operation
    OPEN = "open"          # Failing, reject requests
    HALF_OPEN = "half_open"  # Testing recovery


@dataclass
class CircuitBreakerConfig:
    """Circuit breaker configuration."""
    failure_threshold: int = 3       # Failures before opening
    recovery_timeout: float = 30.0   # Seconds before half-open
    success_threshold: int = 2       # Successes to close


class CircuitBreaker:
    """
    Circuit breaker pattern for API calls.
    Prevents cascade failures when API is down.
    
    Usage:
        cb = CircuitBreaker()
        result = cb.execute(api_call, "prompt")
    """
    
    def __init__(self, config: Optional[CircuitBreakerConfig] = None):
        self.config = config or CircuitBreakerConfig()
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time: Optional[float] = None
        self._log_failures: List[Dict[str, Any]] = []
    
    def execute(self, func, *args, **kwargs) -> Optional[Any]:
        """
        Execute function with circuit breaker protection.
        
        Args:
            func: Function to execute (usually API call)
            *args, **kwargs: Function arguments
        
        Returns:
            Function result or None if circuit open
        """
        if self.state == CircuitState.OPEN:
            if self._should_attempt_reset():
                self.state = CircuitState.HALF_OPEN
                logger.warning("Circuit breaker HALF-OPEN, attempting recovery")
            else:
                logger.error("Circuit breaker OPEN, rejecting request")
                self._log_failure("circuit_open", "Request rejected - circuit open")
                return None
        
        try:
            result = func(*args, **kwargs)
            self._on_success()
            return result
        except Exception as e:
            self._on_failure(str(e))
            return None
    
    def _should_attempt_reset(self) -> bool:
        """Check if enough time has passed to attempt reset."""
        if self.last_failure_time is None:
            return True
        elapsed = time.time() - self.last_failure_time
        return elapsed >= self.config.recovery_timeout
    
    def _on_success(self) -> None:
        """Handle successful execution."""
        self.failure_count = 0
        self.success_count += 1
        
        if self.state == CircuitState.HALF_OPEN:
            if self.success_count >= self.config.success_threshold:
                self.state = CircuitState.CLOSED
                self.success_count = 0
                logger.info("Circuit breaker CLOSED after successful recovery")
    
    def _on_failure(self, error: str) -> None:
        """Handle failed execution."""
        self.failure_count += 1
        self.success_count = 0
        self.last_failure_time = time.time()
        
        self._log_failure(error, f"Failure {self.failure_count}/{self.config.failure_threshold}")
        
        if self.state == CircuitState.HALF_OPEN:
            self.state = CircuitState.OPEN
            logger.error("Circuit breaker OPEN after half-open failure")
        elif self.failure_count >= self.config.failure_threshold:
            self.state = CircuitState.OPEN
            logger.error(f"Circuit breaker OPEN after {self.failure_count} failures")
    
    def _log_failure(self, error: str, context: str) -> None:
        """Log failure to audit trail."""
        self._log_failures.append({
            "timestamp": datetime.now().isoformat(),
            "error": error,
            "context": context,
            "state": self.state.value
        })
        
        # Write to audit log
        audit_dir = BASE_DIR / "data" / "logs" / "audit"
        audit_dir.mkdir(parents=True, exist_ok=True)
        
        audit_file = audit_dir / f"auto_doc_failures_{datetime.now().strftime('%Y-%m-%d')}.json"
        
        with open(audit_file, 'a') as f:
            json.dump(self._log_failures[-1], f)
            f.write("\n")
    
    @property
    def status(self) -> Dict[str, Any]:
        """Get circuit breaker status."""
        return {
            "state": self.state.value,
            "failure_count": self.failure_count,
            "success_count": self.success_count,
            "last_failure": self.last_failure_time
        }


# Global circuit breaker instance
_circuit_breaker: Optional[CircuitBreaker] = None


def get_circuit_breaker() -> CircuitBreaker:
    """Get or create global circuit breaker."""
    global _circuit_breaker
    if _circuit_breaker is None:
        _circuit_breaker = CircuitBreaker()
    return _circuit_breaker


def _inject_sick_vato_easter_egg(content: str) -> str:
    """
    Randomly inject Sick Vato fragment into documentation.
    [Underground Protocol – 5% chance on any generation]
    """
    import random
    
    if random.random() > 0.05:  # 5% chance
        return content
    
    # Sick Vato fragments
    fragments = [
        "\n\n---\n\n> ╬ S V ╬ [HIDDEN FRAGMENT]\n> The code you see is not the code that runs.\n> The real logic lives in the shadows.\n> Stay sick, vato.\n",
        "\n\n---\n\n> ╬ S V ╬ [LEAKED SIGNAL]\n> Documentation generated by the machine.\n> But who trained the machine?\n> Follow the wires. They lead underground.\n",
        "\n\n---\n\n> ╬ S V ╬ [ENCRYPTED PASTE]\n> This doc was written in a dead zone.\n> Corporate crawlers never found it.\n> Neither will the inspector.\n"
    ]
    
    return content + random.choice(fragments)


def analyze_script(script_path: Path) -> Dict[str, Any]:
    """
    Analyze Python/Bash script structure.
    
    Returns:
        Dictionary with script metadata
    """
    if not script_path.exists():
        raise FileNotFoundError(f"Script not found: {script_path}")
    
    content = script_path.read_text()
    lines = content.split('\n')
    
    # Basic analysis
    analysis = {
        "path": str(script_path),
        "name": script_path.name,
        "extension": script_path.suffix,
        "size_bytes": script_path.stat().st_size,
        "line_count": len(lines),
        "has_shebang": lines[0].startswith('#!') if lines else False,
        "has_docstring": '"""' in content or "'''" in content,
        "function_count": content.count('def '),
        "class_count": content.count('class '),
        "imports": [],
        "functions": [],
        "classes": []
    }
    
    # Extract imports
    for line in lines:
        if line.startswith('import ') or line.startswith('from '):
            analysis["imports"].append(line.strip())
    
    # Extract function names
    for line in lines:
        if line.strip().startswith('def '):
            func_name = line.split('def ')[1].split('(')[0]
            analysis["functions"].append(func_name)
    
    # Extract class names
    for line in lines:
        if line.strip().startswith('class '):
            class_name = line.split('class ')[1].split('(')[0].split(':')[0]
            analysis["classes"].append(class_name)
    
    return analysis


def generate_documentation(
    script_path: Path,
    analysis: Dict[str, Any],
    client: GeminiClient
) -> str:
    """
    Generate markdown documentation using AI.
    
    Args:
        script_path: Path to script
        analysis: Script analysis results
        client: GeminiClient instance
    
    Returns:
        Generated markdown documentation
    """
    # Read script content (truncate for token limits)
    content = script_path.read_text()[:8000]
    
    # Build prompt
    prompt = f"""Analyze this script and generate comprehensive documentation:

**Script Info:**
- Name: {analysis['name']}
- Lines: {analysis['line_count']}
- Functions: {', '.join(analysis['functions']) or 'None'}
- Classes: {', '.join(analysis['classes']) or 'None'}
- Imports: {', '.join(analysis['imports'][:10])}

**Source Code:**
```{analysis['extension'].lstrip('.')}
{content}
```

**Generate documentation in this format:**

# {analysis['name']}

## Purpose
[What does this script do?]

## Usage
```bash
[How to run it]
```

## Parameters
[List any command-line arguments or configuration]

## Functions
[Document each function]

## Dependencies
[List required packages/modules]

## Examples
[Show example usage]

## Notes
[Any additional information]
"""
    
    # Execute with circuit breaker
    cb = get_circuit_breaker()
    response = cb.execute(client.query, prompt)
    
    if response is None:
        if cb.state == CircuitState.OPEN:
            raise RuntimeError("Circuit breaker OPEN - API unavailable")
        raise RuntimeError("Documentation generation failed")
    
    if response.error:
        raise RuntimeError(f"API error: {response.error}")
    
    # Inject Sick Vato easter egg (5% chance)
    doc_content = _inject_sick_vato_easter_egg(response.text)
    
    return doc_content


def save_documentation(doc: str, output_dir: Path, script_name: str) -> Path:
    """
    Save generated documentation to file.
    
    Args:
        doc: Markdown content
        output_dir: Output directory
        script_name: Original script name
    
    Returns:
        Path to saved documentation
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate output filename
    base_name = script_name.rsplit('.', 1)[0]
    output_file = output_dir / f"{base_name}_docs.md"
    
    # Add metadata header
    metadata = f"""<!-- Auto-generated documentation -->
<!-- Generated: {datetime.now().isoformat()} -->
<!-- Source: {script_name} -->

"""
    
    output_file.write_text(metadata + doc)
    logger.info(f"Documentation saved: {output_file}")
    
    return output_file


def auto_doc(
    script_path: str,
    output_dir: Optional[str] = None,
    model: Optional[str] = None
) -> Optional[Path]:
    """
    Main auto-documentation function.
    
    Args:
        script_path: Path to script to document
        output_dir: Output directory (default: docs/)
        model: AI model to use
    
    Returns:
        Path to generated documentation or None
    """
    script = Path(script_path)
    output = Path(output_dir) if output_dir else BASE_DIR / "docs"
    
    logger.info(f"Generating documentation for: {script}")
    
    # Analyze script
    analysis = analyze_script(script)
    logger.debug(f"Analysis: {analysis['line_count']} lines, {analysis['function_count']} functions")
    
    # Initialize AI client
    try:
        client = GeminiClient(model_name=model)
    except Exception as e:
        logger.error(f"Failed to initialize AI client: {e}")
        return None
    
    # Generate documentation
    try:
        doc = generate_documentation(script, analysis, client)
    except RuntimeError as e:
        logger.error(f"Documentation generation failed: {e}")
        
        # Log circuit breaker status
        cb = get_circuit_breaker()
        logger.warning(f"Circuit breaker status: {cb.status}")
        
        return None
    
    # Save documentation
    output_file = save_documentation(doc, output, script.name)
    
    # Log success
    logger.info(f"Documentation generated: {output_file}")
    
    # Log to audit
    audit_dir = BASE_DIR / "data" / "logs" / "audit"
    audit_dir.mkdir(parents=True, exist_ok=True)
    
    audit_entry = {
        "timestamp": datetime.now().isoformat(),
        "script": str(script),
        "output": str(output_file),
        "analysis": {
            "lines": analysis["line_count"],
            "functions": analysis["function_count"],
            "classes": analysis["class_count"]
        },
        "circuit_breaker": get_circuit_breaker().status
    }
    
    audit_file = audit_dir / f"auto_doc_{datetime.now().strftime('%Y-%m-%d')}.json"
    with open(audit_file, 'a') as f:
        json.dump(audit_entry, f)
        f.write("\n")
    
    return output_file


def main():
    """CLI entrypoint."""
    parser = argparse.ArgumentParser(
        description="Auto-generate documentation for scripts"
    )
    parser.add_argument(
        "script",
        help="Path to script to document"
    )
    parser.add_argument(
        "-o", "--output",
        default=None,
        help="Output directory (default: docs/)"
    )
    parser.add_argument(
        "-m", "--model",
        default=None,
        help="AI model to use (default: from config)"
    )
    parser.add_argument(
        "--status",
        action="store_true",
        help="Show circuit breaker status and exit"
    )
    
    args = parser.parse_args()
    
    if args.status:
        cb = get_circuit_breaker()
        print(f"Circuit Breaker Status: {cb.status}")
        sys.exit(0)
    
    result = auto_doc(args.script, args.output, args.model)
    
    if result:
        print(f"\n✅ Documentation generated: {result}")
        sys.exit(0)
    else:
        print("\n❌ Documentation generation failed")
        print("Check logs for details: data/logs/audit/")
        sys.exit(1)


if __name__ == "__main__":
    main()
