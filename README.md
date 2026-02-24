# 🏛️ Imperial Intelligence Forge

> **Classification:** Sovereign Repository
> **Standard:** SRS-2026
> **Generated:** 2026-02-24

---

# AI Lab – Three-Layer Architecture

**Turbo Fleet Command – Mobile-First AI Automation**

*80/20 Efficiency. Termux-Native. Android-Ready.*

---

## Overview

AI Lab is a personal automation repository blending Python/Bash scripting with AI tool integrations (Gemini, DeepSeek, Claude, Mistral). Built on the **Three-Layer Pattern** for maximum readability, testability, and scalability.

**Philosophy:** High-impact results with minimal effort. Every script saves 80% time with 20% code.

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                 PRESENTATION LAYER                       │
│  (CLI entrypoints, APIs, user interaction)              │
│  ┌─────────────────┐  ┌─────────────────┐               │
│  │  presentation/  │  │  scripts/       │               │
│  │  ├── cli/       │  │  ├── quick/     │               │
│  │  └── api/       │  │  └── cron/      │               │
│  └─────────────────┘  └─────────────────┘               │
└─────────────────────────────────────────────────────────┘
                          ▼
┌─────────────────────────────────────────────────────────┐
│                  SERVICE LAYER                           │
│  (Business logic, orchestration, core functions)        │
│  ┌─────────────────┐  ┌─────────────────┐               │
│  │  service/       │  │  utils/         │               │
│  │  ├── automation/│  │  ├── config.py  │               │
│  │  └── logic/     │  │  └── logger.py  │               │
│  └─────────────────┘  └─────────────────┘               │
└─────────────────────────────────────────────────────────┘
                          ▼
┌─────────────────────────────────────────────────────────┐
│                   DATA LAYER                             │
│  (Persistence: JSON lore, structured data, caches)      │
│  ┌─────────────────┐  ┌─────────────────┐               │
│  │  data/          │  │  tests/         │               │
│  │  ├── lore/      │  │  ├── unit/      │               │
│  │  └── storage/   │  │  └── integration/               │
│  └─────────────────┘  └─────────────────┘               │
└─────────────────────────────────────────────────────────┘
```

### Layer Responsibilities

| Layer | Directory | Purpose | Rules |
|-------|-----------|---------|-------|
| **Presentation** | `presentation/cli`, `presentation/api` | User interaction, input parsing, output formatting | No business logic. Thin wrappers only. |
| **Service** | `service/automation`, `service/logic` | Core processing, API orchestration, error handling | No direct user I/O. Pure functions where possible. |
| **Data** | `data/lore`, `data/storage` | Structured storage, caching, retrieval | No processing. Schema validation only. |

---

## Quick Start

### Prerequisites (Termux)

```bash
# Install Python and dependencies
pkg install python rust -y
pip install requests python-dotenv pytest

# Clone the lab
git clone https://github.com/Turbo-the-tech-dev/ai-lab.git
cd ai-lab

# Run first script
python presentation/cli/main.py --help
```

### CLI Commands

```bash
# Main entrypoint
python presentation/cli/main.py <command> [options]

# Quick scripts (no imports needed)
bash scripts/quick/gemini-query.sh "your question"

# Daily automation
bash scripts/cron/daily-digest.sh
```

---

## Core Modules

### 1. Gemini Automation Wrapper (`service/automation/gemini_client.py`)

```python
# 80/20: 20 lines handle 80% of API interactions
from gemini_wrapper import GeminiClient

client = GeminiClient()
response = client.query("Explain quantum computing")
print(response.text)
```

### 2. Daily Tech Digest (`scripts/cron/daily_digest.sh`)

```bash
# Runs at 08:00 daily via termux-job
# Scrapes AI news → JSON → data/lore/daily/YYYY-MM-DD.json
bash scripts/cron/daily_digest.sh
```

### 3. Auto-Doc Generator (`service/logic/auto_doc.py`)

```python
# Analyzes code → generates README via AI
from auto_doc import generate_docs
generate_docs("path/to/script.py", output="docs/")
```

---

## Data Layer Structure

### Lore (Structured Knowledge)

```
data/lore/
├── daily/              # Daily tech digests
│   └── 2026-02-24.json
├── prompts/            # Refined prompt templates
│   ├── code-review.json
│   └── story-forge.json
└── spy_drops/          # [Sick Vato] Shadow knowledge
    └── fragment_047.json
```

### Storage (Caches & State)

```
data/storage/
├── cache/              # API response caches
├── state.json          # Application state
└── config.local.json   # Local overrides (gitignored)
```

---

## The 80/20 Python Mechanic

**Principle:** Write minimal code that handles maximum cases.

### Example: API Client (15 lines)

```python
# service/automation/api_base.py
import requests, os
from typing import Optional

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

**Why 80/20?**
- Handles auth, sessions, errors, timeouts
- Reusable across all API integrations
- 15 lines replace 100+ lines of scattered code

---

## Sick Vato Protocol (Tech-Noir Mode)

**WARNING:** Underground features. Use in dead zones only.

```bash
# Activate Spy Radio
python presentation/cli/spy_radio.py --scan

# Output includes hidden lore fragments
╬ S V ╬ [Fragment #47 decrypted]
```

See `docs/sick-vato-protocol.md` for full narrative.

---

## Testing

```bash
# Run all tests
pytest tests/ -v

# Service layer only
pytest tests/unit/service/ -v

# Integration tests (requires API keys)
pytest tests/integration/ -v --api-keys
```

---

## Roadmap

| Week | Focus | Deliverables |
|------|-------|--------------|
| 1 | Foundation | Three-Layer structure, initial audit |
| 2 | Refactor | Migrate scripts, enforce layers |
| 3 | Mechanic's Guide | 5 high-impact automation chapters |
| 4 | Integration | Tests, README, baseline |

---

## License

MIT – Forge freely, Commander.

---

*Built under the watchful gaze of the Dark Lord.*  
*Turbo Fleet Command | Week 2026-09*
