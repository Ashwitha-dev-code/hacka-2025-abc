#!/bin/bash
# Bash script to set up Azure DevOps deployment
# Run this script from the project root directory

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Check arguments
if [ $# -lt 2 ]; then
    echo -e "${RED}Usage: $0 <OrganizationName> <ProjectName> [RepositoryUrl]${NC}"
    echo "Example: $0 myorg vendor-onboarding"
    exit 1
fi

ORGANIZATION_NAME=$1
PROJECT_NAME=$2
REPOSITORY_URL=${3:-"https://dev.azure.com/$ORGANIZATION_NAME/$PROJECT_NAME/_git/$PROJECT_NAME"}

echo -e "${CYAN}========================================${NC}"
echo -e "${CYAN}Azure DevOps Setup Script${NC}"
echo -e "${CYAN}========================================${NC}"
echo ""

# Check if git is installed
if ! command -v git &> /dev/null; then
    echo -e "${RED}ERROR: Git is not installed. Please install Git first.${NC}"
    exit 1
fi

# Check if Azure CLI is installed
if ! command -v az &> /dev/null; then
    echo -e "${YELLOW}WARNING: Azure CLI is not installed. Some features may not work.${NC}"
    echo -e "${YELLOW}Install from: https://aka.ms/installazurecli${NC}"
fi

# Check if we're in a git repository
if [ ! -d .git ]; then
    echo -e "${YELLOW}Initializing Git repository...${NC}"
    git init
    echo -e "${GREEN}Git repository initialized.${NC}"
fi

# Check if .gitignore exists
if [ ! -f .gitignore ]; then
    echo -e "${YELLOW}WARNING: .gitignore file not found. Creating one...${NC}"
    cp Cursor/.gitignore .gitignore 2>/dev/null || true
fi

# Add all files
echo -e "${YELLOW}Adding files to Git...${NC}"
git add .

# Check if there are changes to commit
if [ -n "$(git status --porcelain)" ]; then
    echo -e "${YELLOW}Creating initial commit...${NC}"
    git commit -m "Initial commit: Vendor Onboarding System"
    echo -e "${GREEN}Initial commit created.${NC}"
else
    echo -e "${GREEN}No changes to commit.${NC}"
fi

# Set up remote repository
echo ""
echo -e "${CYAN}Repository URL: $REPOSITORY_URL${NC}"
echo ""

# Check if remote already exists
if git remote get-url origin &> /dev/null; then
    REMOTE_URL=$(git remote get-url origin)
    echo -e "${YELLOW}Remote 'origin' already exists: $REMOTE_URL${NC}"
    read -p "Do you want to update it? (y/n): " update
    if [ "$update" = "y" ] || [ "$update" = "Y" ]; then
        git remote set-url origin "$REPOSITORY_URL"
        echo -e "${GREEN}Remote updated.${NC}"
    fi
else
    git remote add origin "$REPOSITORY_URL"
    echo -e "${GREEN}Remote 'origin' added.${NC}"
fi

# Create main branch if it doesn't exist
CURRENT_BRANCH=$(git branch --show-current 2>/dev/null || echo "")
if [ -z "$CURRENT_BRANCH" ]; then
    echo -e "${YELLOW}Creating main branch...${NC}"
    git branch -M main
    echo -e "${GREEN}Main branch created.${NC}"
fi

# Display next steps
echo ""
echo -e "${CYAN}========================================${NC}"
echo -e "${CYAN}Next Steps:${NC}"
echo -e "${CYAN}========================================${NC}"
echo ""
echo -e "${YELLOW}1. Create Personal Access Token (PAT):${NC}"
echo -e "   Go to: https://dev.azure.com/$ORGANIZATION_NAME/_usersSettings/tokens"
echo -e "   Click 'New Token'"
echo -e "   Name: Azure DevOps Deployment"
echo -e "   Scopes: Code (Read & Write)"
echo -e "   Click 'Create' and COPY THE TOKEN"
echo ""
echo -e "${YELLOW}2. Push code to Azure DevOps:${NC}"
echo -e "   git push -u origin main"
echo -e "   (Use your PAT as password when prompted)"
echo ""
echo -e "${YELLOW}3. Set up Service Connection:${NC}"
echo -e "   Go to: https://dev.azure.com/$ORGANIZATION_NAME/$PROJECT_NAME/_settings/adminservices"
echo -e "   Click 'New service connection'"
echo -e "   Select 'Azure Resource Manager'"
echo -e "   Name: Azure-Service-Connection"
echo ""
echo -e "${YELLOW}4. Create Pipelines:${NC}"
echo -e "   Go to: https://dev.azure.com/$ORGANIZATION_NAME/$PROJECT_NAME/_build"
echo -e "   Click 'New pipeline'"
echo -e "   Select 'Azure Repos Git'"
echo -e "   Choose your repository"
echo -e "   Select 'Existing Azure Pipelines YAML file'"
echo -e "   Choose: azure-pipelines-backend.yml"
echo ""
echo -e "${YELLOW}5. Configure Pipeline Variables:${NC}"
echo -e "   See: Cursor/docs/AZURE_DEVOPS_DEPLOYMENT.md"
echo ""
echo -e "${CYAN}========================================${NC}"
echo -e "${GREEN}Setup Complete!${NC}"
echo -e "${CYAN}========================================${NC}"

