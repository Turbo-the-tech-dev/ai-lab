# 🏛️ Imperial Intelligence Forge

> **Classification:** Sovereign Repository
> **Standard:** SRS-2026
> **Generated:** 2026-02-24

---

# Imperial Codespaces Deployment Guide

**By Order of Lord Vader**

Deploy GitHub Codespaces across the Imperial Arsenal with one command.

---

## Quick Start

### One-Liner Deployment (Any Repo)

```bash
mkdir -p .devcontainer && cat > .devcontainer/devcontainer.json << 'IMPERIAL'
{
  "name": "Darth Vader's AI Lab Empire",
  "image": "mcr.microsoft.com/devcontainers/python:3.12-bookworm",
  "features": {
    "ghcr.io/devcontainers/features/git:1": {},
    "ghcr.io/devcontainers/features/github-cli:1": {},
    "ghcr.io/devcontainers/features/python:1": {}
  },
  "postCreateCommand": "pip install -r requirements.txt --quiet 2>/dev/null || true && echo 'alias deathstar=\"cd /workspace/ai-lab && ./presentation/cli/deathstar.sh\"' >> ~/.bashrc && echo 'The Dark Side is strong with this Codespace... ╬ S V ╬'",
  "customizations": {
    "vscode": {
      "extensions": ["ms-python.python", "github.copilot", "charliermarsh.ruff"]
    }
  }
}
IMPERIAL
```

### Mass Deployment Script

```bash
# From ai-lab directory
./scripts/deploy-codespaces.sh "ai-lab DEATHSTAR Electrician prompt-marketplace"
```

---

## Master Template Location

```
ai-lab/.devcontainer/devcontainer.json
```

This is the **canonical Imperial Codespaces configuration**. All repositories should synchronize with this template.

---

## Features Included

| Feature | Version | Purpose |
|---------|---------|---------|
| Python | 3.12 | AI Lab core runtime |
| Git | Latest | Version control |
| GitHub CLI | Latest | Repo management |
| Node.js | Latest | Optional frontend |

### Pre-installed VS Code Extensions

- `ms-python.python` – Python language support
- `ms-python.vscode-pylance` – Type checking
- `github.copilot` – AI pair programming
- `github.copilot-chat` – Conversational AI
- `charliermarsh.ruff` – Fast linting
- `ms-python.black-formatter` – Code formatting
- `ms-python.pylint` – Static analysis
- `eamodio.gitlens` – Git supercharged
- `github.vscode-pull-request-github` – PR management

### Post-Create Commands

```bash
# 1. Install Python dependencies
pip install -r requirements.txt --quiet

# 2. Configure DEATHSTAR alias
alias deathstar="cd /workspace/ai-lab && ./presentation/cli/deathstar.sh"
alias ai-lab="cd /workspace/ai-lab"

# 3. Display Imperial welcome
echo "The Dark Side is strong with this Codespace... ╬ S V ╬"
```

---

## Secrets Configuration

Developers must configure these secrets in their Codespace:

| Secret | Description |
|--------|-------------|
| `GEMINI_API_KEY` | Google Gemini API for AI queries |
| `ANTHROPIC_API_KEY` | Anthropic Claude API |
| `GITHUB_TOKEN` | GitHub Personal Access Token |

**Configure in Codespace:**
```bash
# Settings → Secrets → Configure secrets
# Or use GitHub CLI:
gh codespace edit -c <codespace-name> --set-secret GEMINI_API_KEY
```

---

## Port Forwarding

| Port | Service | Auto-Forward |
|------|---------|--------------|
| 8000 | AI Lab API | Notify |
| 8080 | Dev Server | Open Browser |

---

## Deployment Checklist

### For Each Repository

- [ ] Copy `.devcontainer/devcontainer.json` from ai-lab
- [ ] Commit with message: `feat: Deploy Imperial Codespaces`
- [ ] Push to GitHub
- [ ] Enable Codespaces: Settings → Code → Codespaces
- [ ] Test: Click "Code" → "Codespaces" → "Create codespace on main"

### Mass Deployment

```bash
# 1. Clone target repos
for r in ai-lab DEATHSTAR Electrician prompt-marketplace; do
    gh repo clone Turbo-the-tech-dev/$r -- --depth 1
done

# 2. Run deployment script
cd ai-lab
./scripts/deploy-codespaces.sh

# 3. Push all changes
for r in ai-lab DEATHSTAR Electrician prompt-marketplace; do
    cd $r && git push origin main && cd ..
done
```

---

## Troubleshooting

### Codespace Won't Build

```bash
# Check devcontainer.json syntax
python3 -c "import json; json.load(open('.devcontainer/devcontainer.json'))"

# Rebuild container
Ctrl+Shift+P → "Codespaces: Rebuild Container"
```

### DEATHSTAR Alias Not Working

```bash
# Source bashrc
source ~/.bashrc

# Or add manually
echo 'alias deathstar="cd /workspace/ai-lab && ./presentation/cli/deathstar.sh"' >> ~/.bashrc
```

### Python Dependencies Missing

```bash
# Reinstall
pip install -r requirements.txt --force-reinstall
```

---

## Repository Status

| Repository | Codespaces Deployed | Status |
|------------|---------------------|--------|
| ai-lab | ✅ | Ready |
| DEATHSTAR | ⏳ | Pending |
| Electrician | ⏳ | Pending |
| Electrician-interview | ⏳ | Pending |
| prompt-marketplace | ⏳ | Pending |
| week-2026-09-nec22082-dweller | ⏳ | Pending |

---

## Lord Vader's Decree

> "Every fortress they open shall awaken under **Imperial control** — DEATHSTAR CLI pre-loaded, Three-Layer Pattern enforced, Sick Vato whispers in the terminal."

**Compliance is mandatory. Excellence is expected. Failure is not an option.**

---

*Turbo Fleet Command | Week 2026-09*

╬ S V ╬ Stay sick, vato ╬ S V ╬
