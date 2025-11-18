#!/bin/bash
# Bash script to create Azure resources for Vendor Onboarding System
# Run this script after logging in with: az login

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Check arguments
if [ $# -lt 2 ]; then
    echo -e "${RED}Usage: $0 <ResourceGroupName> <Location> [SubscriptionId]${NC}"
    echo "Example: $0 vendor-onboarding-rg eastus"
    exit 1
fi

RESOURCE_GROUP_NAME=$1
LOCATION=$2
SUBSCRIPTION_ID=${3:-""}

echo -e "${CYAN}========================================${NC}"
echo -e "${CYAN}Azure Resource Provisioning Script${NC}"
echo -e "${CYAN}========================================${NC}"
echo ""

# Check if logged in
if ! az account show &> /dev/null; then
    echo -e "${YELLOW}Please log in to Azure first:${NC}"
    echo -e "az login"
    exit 1
fi

# Set subscription if provided
if [ -n "$SUBSCRIPTION_ID" ]; then
    echo -e "${YELLOW}Setting subscription to: $SUBSCRIPTION_ID${NC}"
    az account set --subscription "$SUBSCRIPTION_ID"
fi

# Get current subscription
CURRENT_SUB=$(az account show --query id -o tsv)
echo -e "${GREEN}Current subscription: $CURRENT_SUB${NC}"
echo ""

# Create resource group
echo -e "${YELLOW}Creating resource group: $RESOURCE_GROUP_NAME${NC}"
az group create --name "$RESOURCE_GROUP_NAME" --location "$LOCATION"
echo -e "${GREEN}Resource group created.${NC}"
echo ""

# Generate unique names
TIMESTAMP=$(date +%Y%m%d%H%M%S)
COSMOS_DB_NAME="vendor-cosmos-$TIMESTAMP"
STORAGE_ACCOUNT_NAME=$(echo "vendorstorage$TIMESTAMP" | tr '[:upper:]' '[:lower:]' | cut -c1-24)
OPENAI_NAME="vendor-openai-$TIMESTAMP"
DOC_INTEL_NAME="vendor-docintel-$TIMESTAMP"
WEB_APP_NAME="vendor-api-$TIMESTAMP"
STATIC_WEB_APP_NAME="vendor-frontend-$TIMESTAMP"

echo -e "${CYAN}Generated resource names:${NC}"
echo -e "  Cosmos DB: $COSMOS_DB_NAME"
echo -e "  Storage Account: $STORAGE_ACCOUNT_NAME"
echo -e "  OpenAI: $OPENAI_NAME"
echo -e "  Document Intelligence: $DOC_INTEL_NAME"
echo -e "  Web App: $WEB_APP_NAME"
echo -e "  Static Web App: $STATIC_WEB_APP_NAME"
echo ""

# Create Cosmos DB
echo -e "${YELLOW}Creating Cosmos DB account...${NC}"
az cosmosdb create \
    --name "$COSMOS_DB_NAME" \
    --resource-group "$RESOURCE_GROUP_NAME" \
    --kind MongoDB \
    --server-version 4.2 \
    --default-consistency-level Eventual \
    --locations regionName="$LOCATION"

echo -e "${YELLOW}Creating Cosmos DB database...${NC}"
az cosmosdb mongodb database create \
    --account-name "$COSMOS_DB_NAME" \
    --resource-group "$RESOURCE_GROUP_NAME" \
    --name procurement

echo -e "${YELLOW}Creating Cosmos DB collections...${NC}"
collections=("Vendordetails" "OTPs" "Followups" "ValidationResults" "BankingDetails" "Businessdetails" "ComplianceCertifications" "ContactDetails")
for collection in "${collections[@]}"; do
    az cosmosdb mongodb collection create \
        --account-name "$COSMOS_DB_NAME" \
        --resource-group "$RESOURCE_GROUP_NAME" \
        --database-name procurement \
        --name "$collection" \
        --shard-key "_id" \
        --throughput 400
done

echo -e "${GREEN}Cosmos DB setup complete.${NC}"
echo ""

# Create Storage Account
echo -e "${YELLOW}Creating Storage Account...${NC}"
az storage account create \
    --name "$STORAGE_ACCOUNT_NAME" \
    --resource-group "$RESOURCE_GROUP_NAME" \
    --location "$LOCATION" \
    --sku Standard_LRS

echo -e "${YELLOW}Creating storage containers...${NC}"
STORAGE_KEY=$(az storage account keys list --name "$STORAGE_ACCOUNT_NAME" --resource-group "$RESOURCE_GROUP_NAME" --query "[0].value" -o tsv)
az storage container create --name documentloading --account-name "$STORAGE_ACCOUNT_NAME" --account-key "$STORAGE_KEY"
az storage container create --name vendor-reports --account-name "$STORAGE_ACCOUNT_NAME" --account-key "$STORAGE_KEY"

echo -e "${GREEN}Storage Account setup complete.${NC}"
echo ""

# Create OpenAI (Note: May require approval)
echo -e "${YELLOW}Creating Azure OpenAI resource...${NC}"
echo -e "${YELLOW}NOTE: Azure OpenAI may require approval. Visit: https://aka.ms/oai/access${NC}"
az cognitiveservices account create \
    --name "$OPENAI_NAME" \
    --resource-group "$RESOURCE_GROUP_NAME" \
    --kind OpenAI \
    --sku S0 \
    --location "$LOCATION" \
    --yes

echo -e "${GREEN}Azure OpenAI resource created. You may need to deploy models separately.${NC}"
echo ""

# Create Document Intelligence
echo -e "${YELLOW}Creating Document Intelligence resource...${NC}"
az cognitiveservices account create \
    --name "$DOC_INTEL_NAME" \
    --resource-group "$RESOURCE_GROUP_NAME" \
    --kind FormRecognizer \
    --sku S0 \
    --location "$LOCATION"

echo -e "${GREEN}Document Intelligence setup complete.${NC}"
echo ""

# Create App Service Plan
echo -e "${YELLOW}Creating App Service Plan...${NC}"
az appservice plan create \
    --name vendor-onboarding-plan \
    --resource-group "$RESOURCE_GROUP_NAME" \
    --sku B1 \
    --is-linux

# Create Web App
echo -e "${YELLOW}Creating Web App...${NC}"
az webapp create \
    --name "$WEB_APP_NAME" \
    --resource-group "$RESOURCE_GROUP_NAME" \
    --plan vendor-onboarding-plan \
    --runtime "PYTHON:3.11"

echo -e "${GREEN}Web App setup complete.${NC}"
echo ""

# Create Static Web App
echo -e "${YELLOW}Creating Static Web App...${NC}"
az staticwebapp create \
    --name "$STATIC_WEB_APP_NAME" \
    --resource-group "$RESOURCE_GROUP_NAME" \
    --location "$LOCATION" \
    --sku Free

echo -e "${GREEN}Static Web App setup complete.${NC}"
echo ""

# Get connection strings and keys
echo -e "${CYAN}========================================${NC}"
echo -e "${CYAN}Resource Information${NC}"
echo -e "${CYAN}========================================${NC}"
echo ""

COSMOS_ENDPOINT=$(az cosmosdb show --name "$COSMOS_DB_NAME" --resource-group "$RESOURCE_GROUP_NAME" --query documentEndpoint -o tsv)
COSMOS_KEY=$(az cosmosdb keys list --name "$COSMOS_DB_NAME" --resource-group "$RESOURCE_GROUP_NAME" --query primaryMasterKey -o tsv)
STORAGE_CONNECTION_STRING=$(az storage account show-connection-string --name "$STORAGE_ACCOUNT_NAME" --resource-group "$RESOURCE_GROUP_NAME" --query connectionString -o tsv)
OPENAI_ENDPOINT=$(az cognitiveservices account show --name "$OPENAI_NAME" --resource-group "$RESOURCE_GROUP_NAME" --query properties.endpoint -o tsv)
OPENAI_KEY=$(az cognitiveservices account keys list --name "$OPENAI_NAME" --resource-group "$RESOURCE_GROUP_NAME" --query key1 -o tsv)
DOC_INTEL_ENDPOINT=$(az cognitiveservices account show --name "$DOC_INTEL_NAME" --resource-group "$RESOURCE_GROUP_NAME" --query properties.endpoint -o tsv)
DOC_INTEL_KEY=$(az cognitiveservices account keys list --name "$DOC_INTEL_NAME" --resource-group "$RESOURCE_GROUP_NAME" --query key1 -o tsv)

echo -e "${YELLOW}Save these values for your pipeline variables:${NC}"
echo ""
echo "COSMOS_ENDPOINT=$COSMOS_ENDPOINT"
echo "COSMOS_KEY=$COSMOS_KEY"
echo "AZURE_STORAGE_CONNECTION_STRING=$STORAGE_CONNECTION_STRING"
echo "AZURE_OPENAI_ENDPOINT=$OPENAI_ENDPOINT"
echo "AZURE_OPENAI_KEY=$OPENAI_KEY"
echo "AZURE_DOC_INTEL_ENDPOINT=$DOC_INTEL_ENDPOINT"
echo "AZURE_DOC_INTEL_KEY=$DOC_INTEL_KEY"
echo "AZURE_WEBAPP_NAME=$WEB_APP_NAME"
echo "AZURE_STATIC_WEB_APP_NAME=$STATIC_WEB_APP_NAME"
echo ""

echo -e "${CYAN}========================================${NC}"
echo -e "${GREEN}Provisioning Complete!${NC}"
echo -e "${CYAN}========================================${NC}"
echo ""
echo -e "${YELLOW}Next steps:${NC}"
echo "1. Copy the values above to Azure DevOps pipeline variables"
echo "2. Configure your pipelines using the YAML files"
echo "3. See: Cursor/docs/AZURE_DEVOPS_DEPLOYMENT.md"

