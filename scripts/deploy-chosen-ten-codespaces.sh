#!/bin/bash
# Imperial Codespaces – The Chosen Ten
# By order of Lord Vader

set -e

echo "╔═══════════════════════════════════════════════════════╗"
echo "║   IMPERIAL CODESPACES – THE CHOSEN TEN                ║"
echo "╚═══════════════════════════════════════════════════════╝"
echo ""

# The 10 chosen repositories
repos=(
  "Turbo-the-tech-dev/Electrician-interview"
  "Turbo-the-tech-dev/ELECTRIAN-LOAD-CALCS"
  "Turbo-the-tech-dev/Electrician-PROMPT-GENIE"
  "Turbo-the-tech-dev/Electrician"
  "Turbo-the-tech-dev/klein"
  "Turbo-the-tech-dev/NFPA"
  "Turbo-the-tech-dev/scripts"
  "Turbo-the-tech-dev/DEATHSTAR"
  "Turbo-the-tech-dev/__TEMPLATES__"
  "Turbo-the-tech-dev/ELECTRICIAN-INDEX"
)

SUCCESS=0
FAILED=0

for repo in "${repos[@]}"; do
  repo_name="${repo#*/}"
  echo "The Empire claims $repo..."
  
  if gh codespace create --repo "$repo" --machine standard --display-name "Vader-$repo_name" --async 2>/dev/null; then
    echo "  ✓ Codespace created"
    SUCCESS=$((SUCCESS + 1))
  else
    echo "  ⚠ This one resists... moving on."
    FAILED=$((FAILED + 1))
  fi
  echo ""
done

echo "═══════════════════════════════════════════════════════"
echo "DEPLOYMENT SUMMARY"
echo "═══════════════════════════════════════════════════════"
echo "  Successful: $SUCCESS"
echo "  Failed: $FAILED"
echo "═══════════════════════════════════════════════════════"
echo ""
echo "It is done. Ten new fortresses now serve the Dark Side."
echo ""
echo "View your Codespaces:"
echo "  https://github.com/codespaces"
echo ""
echo "╬ S V ╬ Stay sick, vato ╬ S V ╬"
