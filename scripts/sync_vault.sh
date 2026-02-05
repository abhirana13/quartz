#!/bin/bash
set -e

# Usage: ./scripts/sync_vault.sh /path/to/source/vault

SOURCE_VAULT="$1"
TARGET_VAULT="vault/"
DOCS_DIR="docs/"

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

if [ -z "$SOURCE_VAULT" ]; then
    echo -e "${RED}Error: Source vault path not provided.${NC}"
    echo "Usage: ./scripts/sync_vault.sh /path/to/source/vault"
    exit 1
fi

if [ ! -d "$SOURCE_VAULT" ]; then
    echo -e "${RED}Error: Source vault directory does not exist: $SOURCE_VAULT${NC}"
    exit 1
fi

echo -e "${BLUE}=== Syncing Vault ===${NC}"
echo "Source: $SOURCE_VAULT"
echo "Target: $TARGET_VAULT"

# Sync files using selective python script (only #publish notes)
python3 scripts/sync_selective.py "$SOURCE_VAULT" "$TARGET_VAULT"

echo -e "${GREEN}Vault sync complete.${NC}"

echo -e "${BLUE}=== Publishing Notes ===${NC}"
# Run the python publisher script
# Assuming it's in the same scripts directory or accessible via path
if [ -f "scripts/publish_notes.py" ]; then
    python3 scripts/publish_notes.py
else
    echo -e "${RED}Error: scripts/publish_notes.py not found.${NC}"
    exit 1
fi

echo -e "${BLUE}=== Committing Changes ===${NC}"

# Add changes to git
git add "$TARGET_VAULT" "$DOCS_DIR"

if git diff --cached --quiet; then
    echo "No changes to commit."
else
    TIMESTAMP=$(date "+%Y-%m-%d %H:%M:%S")
    git commit -m "Auto-sync vault: $TIMESTAMP"
    
    echo -e "${BLUE}=== Pushing to Remote ===${NC}"
    git push
    echo -e "${GREEN}Successfully pushed changes.${NC}"
fi

echo -e "${GREEN}Done.${NC}"
