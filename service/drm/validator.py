#!/usr/bin/env python3
"""
AI Lab – Electrician Prompt Validator
Service Layer: Validates electrical safety prompts with circuit-breaker pattern.
80/20 Principle: Single validator handles all prompt products.

[Sick Vato Protocol: Easter eggs on validation failure]

Usage:
    python validator.py prompts/example_products.json
    deathstar marketplace --validate prompts/example_products.json
"""

import json
import hashlib
import sys
import re
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

# Add parent directory for imports
BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

from utils.logger import get_logger
from utils.sick_vato import maybe_trigger_easter_egg

logger = get_logger(__name__)


class ValidationState(Enum):
    """Validation circuit breaker states."""
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


@dataclass
class ValidationResult:
    """Result of prompt validation."""
    valid: bool
    errors: List[str]
    warnings: List[str]
    sha256_hash: Optional[str] = None
    buyer_watermark: Optional[str] = None


class ValidatorCircuitBreaker:
    """Circuit breaker for validation failures."""
    
    def __init__(self, failure_threshold: int = 5, recovery_timeout: float = 60.0):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.state = ValidationState.CLOSED
        self.failure_count = 0
        self.last_failure_time: Optional[float] = None
    
    def record_failure(self) -> None:
        """Record a validation failure."""
        self.failure_count += 1
        self.last_failure_time = datetime.now().timestamp()
        
        if self.failure_count >= self.failure_threshold:
            self.state = ValidationState.OPEN
            logger.error(f"Validator circuit breaker OPEN after {self.failure_count} failures")
    
    def record_success(self) -> None:
        """Record a validation success."""
        self.failure_count = 0
        if self.state == ValidationState.HALF_OPEN:
            self.state = ValidationState.CLOSED
            logger.info("Validator circuit breaker CLOSED after recovery")
    
    def can_validate(self) -> bool:
        """Check if validation is allowed."""
        if self.state == ValidationState.CLOSED:
            return True
        
        if self.state == ValidationState.OPEN:
            if self.last_failure_time is None:
                return True
            elapsed = datetime.now().timestamp() - self.last_failure_time
            if elapsed >= self.recovery_timeout:
                self.state = ValidationState.HALF_OPEN
                logger.warning("Validator circuit breaker HALF-OPEN, attempting recovery")
                return True
            return False
        
        return True  # HALF_OPEN allows attempts


# Global circuit breaker
_validator_cb: Optional[ValidatorCircuitBreaker] = None


def get_validator_cb() -> ValidatorCircuitBreaker:
    """Get or create global validator circuit breaker."""
    global _validator_cb
    if _validator_cb is None:
        _validator_cb = ValidatorCircuitBreaker()
    return _validator_cb


def validate_slug(slug: str) -> Tuple[bool, str]:
    """Validate slug format (kebab-case)."""
    pattern = r'^[a-z0-9]+(-[a-z0-9]+)*$'
    if re.match(pattern, slug):
        return True, ""
    return False, f"Invalid slug format: '{slug}' (must be kebab-case)"


def validate_semver(version: str) -> Tuple[bool, str]:
    """Validate semantic version."""
    pattern = r'^\d+\.\d+\.\d+$'
    if re.match(pattern, version):
        return True, ""
    return False, f"Invalid semver: '{version}' (expected x.y.z)"


def validate_iso_date(date_str: str) -> Tuple[bool, str]:
    """Validate ISO 8601 date."""
    try:
        datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        return True, ""
    except ValueError:
        return False, f"Invalid ISO date: '{date_str}'"


def validate_field_type(value: Any, expected_type: str, field_name: str) -> Tuple[bool, str]:
    """Validate field type."""
    type_map = {
        "string": str,
        "number": (int, float),
        "integer": int,
        "boolean": bool,
        "array": list,
        "object": dict
    }
    
    expected = type_map.get(expected_type)
    if expected is None:
        return True, ""  # Unknown type, skip
    
    if isinstance(value, expected):
        return True, ""
    return False, f"Field '{field_name}' must be {expected_type}, got {type(value).__name__}"


def calculate_sha256(content: str) -> str:
    """Calculate SHA-256 hash of content."""
    return hashlib.sha256(content.encode('utf-8')).hexdigest()


def validate_prompt_product(product: Dict[str, Any]) -> ValidationResult:
    """
    Validate a single prompt product.
    
    Checks:
    - Required fields present
    - Field types correct
    - Slug format valid
    - Semver version
    - ISO date format
    - SHA-256 integrity
    """
    errors = []
    warnings = []
    
    # Required fields
    required = ["id", "name", "description", "category", "price", "prompt", "output_schema"]
    for field in required:
        if field not in product:
            errors.append(f"Missing required field: {field}")
    
    if errors:
        return ValidationResult(valid=False, errors=errors, warnings=warnings)
    
    # Validate id (slug format)
    valid, msg = validate_slug(product["id"])
    if not valid:
        errors.append(msg)
    
    # Validate version (semver)
    if "version" in product:
        valid, msg = validate_semver(product["version"])
        if not valid:
            warnings.append(msg)
    
    # Validate created date (ISO)
    if "created" in product:
        valid, msg = validate_iso_date(product["created"])
        if not valid:
            warnings.append(msg)
    
    # Validate field types
    type_checks = [
        ("name", "string"),
        ("description", "string"),
        ("price", "number"),
        ("prompt", "string"),
        ("drm_enabled", "boolean")
    ]
    
    for field, expected_type in type_checks:
        if field in product:
            valid, msg = validate_field_type(product[field], expected_type, field)
            if not valid:
                errors.append(msg)
    
    # Validate variables schema
    if "variables" in product:
        if not isinstance(product["variables"], dict):
            errors.append("'variables' must be an object")
        else:
            for var_name, var_schema in product["variables"].items():
                if "type" not in var_schema:
                    warnings.append(f"Variable '{var_name}' missing 'type' field")
    
    # Validate output schema
    if "output_schema" in product:
        if not isinstance(product["output_schema"], dict):
            errors.append("'output_schema' must be an object")
    
    # Calculate SHA-256 hash
    content_for_hash = json.dumps(product, sort_keys=True)
    sha256_hash = calculate_sha256(content_for_hash)
    
    # DRM watermark (if enabled)
    buyer_watermark = None
    if product.get("drm_enabled"):
        timestamp = datetime.now().isoformat()
        watermark_data = f"buyer_id|{product['id']}|{timestamp}"
        buyer_watermark = calculate_sha256(watermark_data)[:16]
    
    return ValidationResult(
        valid=len(errors) == 0,
        errors=errors,
        warnings=warnings,
        sha256_hash=sha256_hash,
        buyer_watermark=buyer_watermark
    )


def validate_prompts_file(file_path: str) -> Dict[str, Any]:
    """
    Validate a prompts JSON file.
    
    Returns:
        Validation summary dictionary
    """
    path = Path(file_path)
    
    if not path.exists():
        return {
            "valid": False,
            "error": f"File not found: {file_path}",
            "products_validated": 0
        }
    
    # Check circuit breaker
    cb = get_validator_cb()
    if not cb.can_validate():
        return {
            "valid": False,
            "error": "Validator circuit breaker OPEN - too many failures",
            "products_validated": 0
        }
    
    # Load JSON with error handling
    try:
        with open(path, 'r') as f:
            content = f.read()
            products = json.loads(content)
    except json.JSONDecodeError as e:
        cb.record_failure()
        # Trigger Sick Vato on malformed JSON
        maybe_trigger_easter_egg()
        return {
            "valid": False,
            "error": f"Invalid JSON: {e.msg}",
            "products_validated": 0
        }
    
    if not isinstance(products, list):
        products = [products]
    
    # Validate each product
    results = []
    total_errors = 0
    
    for i, product in enumerate(products):
        result = validate_prompt_product(product)
        results.append({
            "id": product.get("id", f"product_{i}"),
            "valid": result.valid,
            "errors": result.errors,
            "warnings": result.warnings,
            "sha256": result.sha256_hash
        })
        
        if result.valid:
            cb.record_success()
        else:
            cb.record_failure()
            total_errors += len(result.errors)
    
    # Trigger Sick Vato if validation failures exceed threshold
    if total_errors >= 3:
        logger.warning(f"Multiple validation failures detected ({total_errors})")
        maybe_trigger_easter_egg()
    
    return {
        "valid": all(r["valid"] for r in results),
        "file": str(path),
        "products_validated": len(results),
        "products_passed": sum(1 for r in results if r["valid"]),
        "products_failed": sum(1 for r in results if not r["valid"]),
        "results": results,
        "circuit_breaker": cb.state.value
    }


def main():
    """CLI entrypoint."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Validate Electrician Prompt Products")
    parser.add_argument("file", help="Path to prompts JSON file")
    parser.add_argument("--status", action="store_true", help="Show circuit breaker status")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    
    args = parser.parse_args()
    
    cb = get_validator_cb()
    
    if args.status:
        status = {"circuit_breaker": cb.state.value, "failure_count": cb.failure_count}
        if args.json:
            print(json.dumps(status, indent=2))
        else:
            print(f"Circuit Breaker: {cb.state.value}")
            print(f"Failure Count: {cb.failure_count}")
        sys.exit(0)
    
    result = validate_prompts_file(args.file)
    
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print("\n" + "=" * 60)
        print("ELECTRICIAN PROMPT VALIDATION REPORT")
        print("=" * 60)
        print(f"File: {result.get('file', 'N/A')}")
        print(f"Products Validated: {result.get('products_validated', 0)}")
        print(f"Passed: {result.get('products_passed', 0)}")
        print(f"Failed: {result.get('products_failed', 0)}")
        print(f"Circuit Breaker: {result.get('circuit_breaker', 'N/A')}")
        
        if result.get("error"):
            print(f"\n❌ ERROR: {result['error']}")
        elif result.get("valid"):
            print("\n✅ ALL PRODUCTS VALID")
        else:
            print("\n❌ VALIDATION FAILURES DETECTED")
            for r in result.get("results", []):
                if not r["valid"]:
                    print(f"\n  {r['id']}:")
                    for err in r["errors"]:
                        print(f"    - {err}")
        
        print("=" * 60)
    
    sys.exit(0 if result.get("valid") else 1)


if __name__ == "__main__":
    main()
