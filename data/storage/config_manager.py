"""
AI Lab – Configuration Manager
Data Layer: Loads and validates configuration from JSON files.
80/20 Principle: Single source of truth for all settings.
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional

# Base directories
BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_EXAMPLE = BASE_DIR / "config.example.json"
CONFIG_LOCAL = BASE_DIR / "config.local.json"


class ConfigError(Exception):
    """Configuration loading or validation error."""
    pass


class Config:
    """
    Central configuration manager.
    
    Usage:
        config = Config()
        api_key = config.get("api_keys.gemini")
        model = config.get("defaults.model", default="gemini-1.5-flash")
    """
    
    def __init__(self, config_path: Optional[Path] = None):
        self.config_path = config_path or CONFIG_LOCAL
        self._config: Dict[str, Any] = {}
        self._load()
    
    def _load(self) -> None:
        """Load configuration from local file or create from example."""
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r') as f:
                    self._config = json.load(f)
            except json.JSONDecodeError as e:
                raise ConfigError(f"Invalid JSON in {self.config_path}: {e}")
        elif CONFIG_EXAMPLE.exists():
            # Auto-create local config from example
            print(f"Creating {self.config_path} from example...")
            with open(CONFIG_EXAMPLE, 'r') as f:
                self._config = json.load(f)
            self.save()
        else:
            raise ConfigError(f"No configuration found at {self.config_path}")
    
    def save(self) -> None:
        """Save current configuration to local file."""
        with open(self.config_path, 'w') as f:
            json.dump(self._config, f, indent=2)
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value using dot notation.
        
        Args:
            key: Dot-separated key path (e.g., "api_keys.gemini")
            default: Default value if key not found
        
        Returns:
            Configuration value or default
        """
        keys = key.split('.')
        value = self._config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any) -> None:
        """
        Set configuration value using dot notation.
        
        Args:
            key: Dot-separated key path
            value: Value to set
        """
        keys = key.split('.')
        config = self._config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
    
    def get_api_key(self, service: str) -> Optional[str]:
        """Get API key for specified service."""
        return self.get(f"api_keys.{service}")
    
    def has_api_key(self, service: str) -> bool:
        """Check if API key exists for service."""
        key = self.get_api_key(service)
        return key is not None and key != "YOUR_GEMINI_KEY"
    
    @property
    def defaults(self) -> Dict[str, Any]:
        """Get default model settings."""
        return self.get("defaults", {})
    
    @property
    def paths(self) -> Dict[str, Any]:
        """Get path configurations."""
        paths = self.get("paths", {})
        # Resolve to absolute paths
        return {
            name: (BASE_DIR / path if not path.startswith('/') else Path(path))
            for name, path in paths.items()
        }
    
    def __repr__(self) -> str:
        return f"Config({self.config_path.name})"


# Global config instance (80/20: reuse instead of recreate)
_config_instance: Optional[Config] = None


def get_config() -> Config:
    """Get or create global config instance."""
    global _config_instance
    if _config_instance is None:
        _config_instance = Config()
    return _config_instance
