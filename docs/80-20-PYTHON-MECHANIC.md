# 🏛️ Imperial Intelligence Forge

> **Classification:** Sovereign Repository
> **Standard:** SRS-2026
> **Generated:** 2026-02-24

---

# The 80/20 Python Mechanic's Guide

**AI Lab – High-Impact Automation with Minimal Code**

*Termux-Native. Android-Ready. Corporate-Resistant.*

---

## Introduction

The 80/20 Principle (Pareto Distribution) states that 80% of results come from 20% of effort. In Python automation, this means:

- **20% of code handles 80% of use cases**
- **20% of scripts save 80% of time**
- **20% of APIs power 80% of features**

This guide identifies that critical 20%. Each chapter is a complete, Termux-compatible automation that saves hours daily.

---

## Chapter 1: The Universal API Client

**Time Saved:** 10+ hours per project  
**Lines of Code:** 15  
**Complexity:** Beginner

### The Problem

Every API integration needs:
- Authentication handling
- Session management
- Error handling
- Timeout logic
- Response parsing

Most developers write 50-100 lines per API. The Mechanic writes 15.

### The Solution

```python
# service/automation/api_base.py
import requests, os
from typing import Optional, Dict

class APIClient:
    def __init__(self, base_url: str, api_key: str):
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        })
        self.base_url = base_url
    
    def post(self, endpoint: str, data: dict) -> Optional[dict]:
        try:
            resp = self.session.post(f"{self.base_url}/{endpoint}", json=data, timeout=30)
            resp.raise_for_status()
            return resp.json()
        except requests.RequestException as e:
            print(f"API Error: {e}")
            return None
```

### Why 80/20?

| Feature | Traditional | Mechanic |
|---------|-------------|----------|
| Auth handling | Per-request | Session-wide |
| Error handling | Try/except everywhere | Single method |
| Reusability | Copy-paste | Inherit class |
| Lines of code | 50-100 per API | 15 base + 5 per API |

### Usage

```python
# Gemini wrapper
class GeminiClient(APIClient):
    def __init__(self):
        super().__init__(
            "https://generativelanguage.googleapis.com/v1beta",
            os.getenv("GEMINI_KEY")
        )
    
    def generate(self, prompt: str) -> Optional[dict]:
        return self.post("models/gemini-pro:generateContent", {
            "contents": [{"parts": [{"text": prompt}]}]
        })

# One line per method. 80/20 achieved.
```

### Termux Installation

```bash
# Install dependencies
pkg install python -y
pip install requests

# Save as service/automation/api_base.py
# Import and extend for any API
```

---

## Chapter 2: Config Manager – Single Source of Truth

**Time Saved:** 5+ hours debugging  
**Lines of Code:** 40  
**Complexity:** Intermediate

### The Problem

- API keys scattered across scripts
- Hardcoded paths breaking on different devices
- No validation, no defaults
- `.env` files everywhere

### The Solution

```python
# data/storage/config_manager.py
import json
from pathlib import Path

class Config:
    def __init__(self, path="config.local.json"):
        self.path = Path(path)
        self._config = self._load()
    
    def _load(self) -> dict:
        if self.path.exists():
            return json.load(open(self.path))
        return {}
    
    def get(self, key: str, default=None):
        """Dot notation: config.get('api_keys.gemini')"""
        keys = key.split('.')
        value = self._config
        for k in keys:
            value = value.get(k) if isinstance(value, dict) else default
        return value or default
    
    def get_api_key(self, service: str) -> str:
        return self.get(f"api_keys.{service}")
```

### Usage

```python
# Anywhere in your code
from data.storage.config_manager import get_config

config = get_config()

# One line for any setting
gemini_key = config.get_api_key("gemini")
model = config.get("defaults.model", "gemini-1.5-flash")
lore_dir = Path(config.get("paths.lore_dir"))
```

### Config File Structure

```json
{
  "api_keys": {
    "gemini": "your-key-here",
    "anthropic": "your-key-here"
  },
  "defaults": {
    "model": "gemini-1.5-flash",
    "temperature": 0.7
  },
  "paths": {
    "lore_dir": "data/lore",
    "storage_dir": "data/storage"
  }
}
```

### Termux Tips

- Store config in project root (gitignored)
- Use `config.example.json` for templates
- Never commit real keys

---

## Chapter 3: Logger – One Logger Rules Them All

**Time Saved:** 3+ hours per project  
**Lines of Code:** 35  
**Complexity:** Intermediate

### The Problem

- `print()` statements everywhere
- No log levels
- No file logging
- Termux notifications missing

### The Solution

```python
# utils/logger.py
import logging
from pathlib import Path

class Logger:
    _loggers = {}
    
    @classmethod
    def get_logger(cls, name: str) -> logging.Logger:
        if name in cls._loggers:
            return cls._loggers[name]
        
        logger = logging.getLogger(name)
        logger.setLevel(logging.INFO)
        
        # Console handler
        ch = logging.StreamHandler()
        ch.setFormatter(logging.Formatter('%(levelname)s: %(message)s'))
        logger.addHandler(ch)
        
        # File handler
        fh = logging.FileHandler('logs/ai_lab.log')
        fh.setLevel(logging.DEBUG)
        logger.addHandler(fh)
        
        cls._loggers[name] = logger
        return logger

def get_logger(name: str):
    return Logger.get_logger(name)
```

### Usage

```python
from utils.logger import get_logger

logger = get_logger(__name__)

logger.info("Process started")
logger.debug("Debug info")
logger.error("Something failed", exc_info=True)
```

### Termux Notifications

```python
def toast(message: str, title: str = "AI Lab"):
    try:
        from termux import api
        api.toast(message, title=title)
    except ImportError:
        pass

# Combine logging with notifications
logger.info("Download complete")
toast("Download complete!")
```

---

## Chapter 4: Daily Tech Digest Automation

**Time Saved:** 1 hour daily  
**Lines of Code:** 25  
**Complexity:** Intermediate

### The Problem

Staying updated on AI news takes:
- Checking multiple sources
- Filtering noise
- Saving relevant articles
- Daily consistency

### The Solution

```bash
#!/bin/bash
# scripts/cron/daily_digest.sh

DATE=$(date +%Y-%m-%d)
OUTPUT="data/lore/daily/${DATE}.json"

# Query Gemini for AI news summary
python -c "
from service.automation.gemini_client import GeminiClient
import json, datetime

client = GeminiClient()
response = client.query('''
Summarize today's top AI news:
1. Major model releases
2. Industry layoffs/hiring
3. Research breakthroughs
4. Policy changes

Format as JSON array with: title, source, summary, impact_score (1-10)
''')

data = {
    'date': str(datetime.date.today()),
    'generated': datetime.datetime.now().isoformat(),
    'digest': response.text  # Parse JSON in production
}

with open('$OUTPUT', 'w') as f:
    json.dump(data, f, indent=2)

print(f'Digest saved: $OUTPUT')
"
```

### Cron Setup (Termux)

```bash
# Install termux-job
pkg install termux-api -y

# Add to crontab (crontab -e)
0 8 * * * bash /path/to/ai-lab/scripts/cron/daily_digest.sh

# Daily at 08:00 – wake up to fresh digest
```

### Output Structure

```json
{
  "date": "2026-02-24",
  "generated": "2026-02-24T08:00:00",
  "digest": [
    {
      "title": "Anthropic Releases Claude 4.6",
      "source": "TechCrunch",
      "summary": "New model features 1M token context...",
      "impact_score": 9
    }
  ]
}
```

---

## Chapter 5: Auto-Doc Generator

**Time Saved:** 2+ hours per project  
**Lines of Code:** 30  
**Complexity:** Advanced

### The Problem

Documentation is:
- Time-consuming
- Often outdated
- Boring to write
- Critical for collaboration

### The Solution

```python
# service/logic/auto_doc.py
from pathlib import Path
from service.automation.gemini_client import GeminiClient

def generate_docs(script_path: str, output_dir: str = "docs/") -> str:
    """Generate README documentation from code."""
    
    # Read source code
    code = Path(script_path).read_text()
    
    # Query AI for documentation
    client = GeminiClient()
    response = client.query(f'''
Analyze this Python script and generate documentation:

{code[:8000]}  # Truncate for token limits

Output format:
# Script Name
## Purpose
## Usage
## Parameters
## Examples
## Dependencies
''')
    
    # Save documentation
    output = Path(output_dir) / f"{Path(script_path).stem}_docs.md"
    output.write_text(response.text)
    
    return str(output)
```

### Usage

```bash
# Generate docs for all scripts
python -c "
from service.logic.auto_doc import generate_docs
from pathlib import Path

for script in Path('scripts').glob('*.py'):
    docs = generate_docs(str(script))
    print(f'Generated: {docs}')
"
```

### 80/20 Rationale

- 30 lines replace 2+ hours of writing
- Consistent format across all docs
- Always up-to-date (regenerate anytime)
- Frees time for actual coding

---

## The Mechanic's Code

1. **Write once, reuse everywhere** (base classes, utilities)
2. **Fail fast, log everything** (error handling, structured logs)
3. **Config over code** (JSON settings, not hardcoded values)
4. **Automate the boring stuff** (cron jobs, AI summaries)
5. **Document with AI** (auto-generate, stay consistent)

---

## Termux Mastery

### Essential Commands

```bash
# Install Python stack
pkg install python rust clang -y

# Virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate

# Run scripts
python presentation/cli/main.py query "Hello AI"

# Background jobs
termux-wake-lock  # Prevent sleep during long runs
```

### File Structure on Termux

```
~/ai-lab/
├── presentation/cli/    # Your entry scripts
├── service/automation/  # API wrappers
├── data/lore/          # JSON outputs
└── config.local.json   # Your settings (gitignored)
```

---

## Final Words

The 80/20 Python Mechanic doesn't write more code. They write **better** code.

Every script in this guide:
- Saves more time than it takes to write
- Replaces 5-10x its length in traditional code
- Works on Termux (mobile-first)
- Integrates with AI (future-proof)

**Stay sick. Stay efficient. Forge on.** ⚡

---

*Turbo Fleet Command | Week 2026-09*
