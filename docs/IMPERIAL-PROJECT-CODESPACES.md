# 🏛️ Imperial Intelligence Forge

> **Classification:** Sovereign Repository
> **Standard:** SRS-2026
> **Generated:** 2026-02-24

---

# Imperial Project & Codespaces Commands

**By Order of Lord Vader**

---

## Make Project Public

### One-Liner
```bash
gh project edit 1 --owner Turbo-the-tech-dev --visibility PUBLIC
```

### If Missing Scopes
```bash
gh auth refresh -s read:project
gh project edit 1 --owner Turbo-the-tech-dev --visibility PUBLIC
```

### Verify
```bash
gh project view 1 --owner Turbo-the-tech-dev
```

---

## Create Codespaces for All Repos

### Prerequisites
```bash
# Authenticate with required scopes
gh auth login --scopes codespace,repo,read:project

# Or refresh existing token
gh auth refresh -s codespace,repo,read:project
```

### Mass Deployment Script
```bash
cd ~/ai-lab
./scripts/imperial-codespaces-all.sh
```

### Manual One-Liner
```bash
for repo in $(gh repo list --limit 1000 --json nameWithOwner -q '.[].nameWithOwner'); do
  gh codespace create --repo "$repo" --machine standard --display-name "Imperial-$(basename $repo)" --async 2>/dev/null || echo "Skipped: $repo"
done
```

---

## View Codespaces

### Web Interface
https://github.com/codespaces

### CLI
```bash
# List all Codespaces
gh codespace list

# View specific Codespace
gh codespace view -c <codespace-name>

# Delete Codespace
gh codespace delete -c <codespace-name>
```

---

## Project Views

| View | URL |
|------|-----|
| View 1 | https://github.com/users/Turbo-the-tech-dev/projects/1/views/1 |
| View 2 | https://github.com/users/Turbo-the-tech-dev/projects/1/views/2 |

---

## Troubleshooting

### "Missing required scopes [read:project]"
```bash
gh auth refresh -s read:project
```

### "Codespace quota exceeded"
- Check quota: https://github.com/settings/billing
- Delete unused Codespaces: `gh codespace delete`

### "No .devcontainer found"
Deploy Codespaces config first:
```bash
./scripts/deploy-codespaces.sh
```

---

## Lord Vader's Decree

> "The galaxy shall tremble under this... excess."

**Compliance is mandatory.**

---

*Turbo Fleet Command | Week 2026-09*

╬ S V ╬ Stay sick, vato ╬ S V ╬
