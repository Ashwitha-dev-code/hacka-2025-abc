#!/bin/bash
# Bash script to push code to Azure DevOps
# Repository: https://dev.azure.com/evoketechnologies/TechTribe/_git/TechTribe
# Branch: master

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

# Repository URL
REPO_URL="https://dev.azure.com/evoketechnologies/TechTribe/_git/TechTribe"
BRANCH_NAME="master"

echo -e "${CYAN}========================================${NC}"
echo -e "${CYAN}Push to Azure DevOps - TechTribe${NC}"
echo -e "${CYAN}========================================${NC}"
echo ""

# Navigate to project root
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_ROOT"

echo -e "${YELLOW}Current directory: $PROJECT_ROOT${NC}"
echo ""

# Step 1: Initialize Git (if not already initialized)
if [ ! -d .git ]; then
    echo -e "${YELLOW}Step 1: Initializing Git repository...${NC}"
    git init
    echo -e "${GREEN}Git repository initialized.${NC}"
else
    echo -e "${GREEN}Step 1: Git repository already initialized.${NC}"
fi
echo ""

# Step 2: Check if remote exists
if git remote get-url origin &> /dev/null; then
    REMOTE_URL=$(git remote get-url origin)
    echo -e "${YELLOW}Step 2: Remote 'origin' already exists: $REMOTE_URL${NC}"
    read -p "Do you want to update it to the new URL? (y/n): " update
    if [ "$update" = "y" ] || [ "$update" = "Y" ]; then
        git remote set-url origin "$REPO_URL"
        echo -e "${GREEN}Remote updated to: $REPO_URL${NC}"
    fi
else
    echo -e "${YELLOW}Step 2: Adding remote 'origin'...${NC}"
    git remote add origin "$REPO_URL"
    echo -e "${GREEN}Remote added: $REPO_URL${NC}"
fi
echo ""

# Step 3: Add all files
echo -e "${YELLOW}Step 3: Adding all files to Git...${NC}"
git add .
echo -e "${GREEN}Files added.${NC}"
echo ""

# Step 4: Check if there are changes to commit
if [ -n "$(git status --porcelain)" ]; then
    echo -e "${YELLOW}Step 4: Creating commit...${NC}"
    read -p "Enter commit message (or press Enter for default): " commit_message
    if [ -z "$commit_message" ]; then
        commit_message="Initial commit: Vendor Onboarding System"
    fi
    git commit -m "$commit_message"
    echo -e "${GREEN}Commit created: $commit_message${NC}"
else
    echo -e "${GREEN}Step 4: No changes to commit.${NC}"
fi
echo ""

# Step 5: Check current branch and switch to master if needed
CURRENT_BRANCH=$(git branch --show-current 2>/dev/null || echo "")
if [ -z "$CURRENT_BRANCH" ]; then
    echo -e "${YELLOW}Step 5: Creating master branch...${NC}"
    git branch -M master
    echo -e "${GREEN}Master branch created.${NC}"
elif [ "$CURRENT_BRANCH" != "master" ]; then
    echo -e "${YELLOW}Step 5: Current branch is '$CURRENT_BRANCH'. Switching to master...${NC}"
    git checkout -b master 2>/dev/null || git branch -M master
    echo -e "${GREEN}Switched to master branch.${NC}"
else
    echo -e "${GREEN}Step 5: Already on master branch.${NC}"
fi
echo ""

# Step 6: Push to Azure DevOps
echo -e "${YELLOW}Step 6: Pushing to Azure DevOps...${NC}"
echo ""
echo -e "${CYAN}IMPORTANT: You will be prompted for credentials.${NC}"
echo -e "${CYAN}Use your Personal Access Token (PAT) as the password.${NC}"
echo ""
echo -e "${YELLOW}If you don't have a PAT, create one at:${NC}"
echo -e "https://dev.azure.com/evoketechnologies/_usersSettings/tokens"
echo ""
echo -e "${YELLOW}PAT Scopes needed: Code (Read & Write)${NC}"
echo ""

read -p "Ready to push? (y/n): " push
if [ "$push" = "y" ] || [ "$push" = "Y" ]; then
    echo ""
    echo -e "${YELLOW}Pushing to origin/master...${NC}"
    git push -u origin master
    
    if [ $? -eq 0 ]; then
        echo ""
        echo -e "${CYAN}========================================${NC}"
        echo -e "${GREEN}SUCCESS! Code pushed to Azure DevOps${NC}"
        echo -e "${CYAN}========================================${NC}"
        echo ""
        echo -e "${YELLOW}Next steps:${NC}"
        echo "1. Go to: https://dev.azure.com/evoketechnologies/TechTribe/_build"
        echo "2. Create a new pipeline"
        echo "3. Select 'Existing Azure Pipelines YAML file'"
        echo "4. Choose: azure-pipelines-backend.yml"
        echo ""
        echo -e "${CYAN}See: docs/AZURE_DEVOPS_DEPLOYMENT.md for detailed setup${NC}"
    else
        echo ""
        echo -e "${RED}Push failed. Common issues:${NC}"
        echo -e "${YELLOW}- Invalid credentials (check your PAT)${NC}"
        echo -e "${YELLOW}- Network connectivity issues${NC}"
        echo -e "${YELLOW}- Branch protection rules${NC}"
        echo ""
        echo -e "${YELLOW}Try again or check the error message above.${NC}"
    fi
else
    echo -e "${YELLOW}Push cancelled. Run this script again when ready.${NC}"
fi

echo ""

