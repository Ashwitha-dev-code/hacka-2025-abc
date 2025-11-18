# PowerShell script to create Azure resources for Vendor Onboarding System
# Run this script after logging in with: az login

param(
    [Parameter(Mandatory=$true)]
    [string]$ResourceGroupName = "vendor-onboarding-rg",
    
    [Parameter(Mandatory=$true)]
    [string]$Location = "eastus",
    
    [Parameter(Mandatory=$false)]
    [string]$SubscriptionId = ""
)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Azure Resource Provisioning Script" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if logged in
$account = az account show 2>$null
if (-not $account) {
    Write-Host "Please log in to Azure first:" -ForegroundColor Yellow
    Write-Host "az login" -ForegroundColor White
    exit 1
}

# Set subscription if provided
if ($SubscriptionId) {
    Write-Host "Setting subscription to: $SubscriptionId" -ForegroundColor Yellow
    az account set --subscription $SubscriptionId
}

# Get current subscription
$currentSub = az account show --query id -o tsv
Write-Host "Current subscription: $currentSub" -ForegroundColor Green
Write-Host ""

# Create resource group
Write-Host "Creating resource group: $ResourceGroupName" -ForegroundColor Yellow
az group create --name $ResourceGroupName --location $Location
Write-Host "Resource group created." -ForegroundColor Green
Write-Host ""

# Generate unique names
$timestamp = Get-Date -Format "yyyyMMddHHmmss"
$cosmosDbName = "vendor-cosmos-$timestamp"
$storageAccountName = "vendorstorage$timestamp".ToLower().Substring(0, [Math]::Min(24, "vendorstorage$timestamp".Length))
$openAiName = "vendor-openai-$timestamp"
$docIntelName = "vendor-docintel-$timestamp"
$webAppName = "vendor-api-$timestamp"
$staticWebAppName = "vendor-frontend-$timestamp"

Write-Host "Generated resource names:" -ForegroundColor Cyan
Write-Host "  Cosmos DB: $cosmosDbName" -ForegroundColor White
Write-Host "  Storage Account: $storageAccountName" -ForegroundColor White
Write-Host "  OpenAI: $openAiName" -ForegroundColor White
Write-Host "  Document Intelligence: $docIntelName" -ForegroundColor White
Write-Host "  Web App: $webAppName" -ForegroundColor White
Write-Host "  Static Web App: $staticWebAppName" -ForegroundColor White
Write-Host ""

# Create Cosmos DB
Write-Host "Creating Cosmos DB account..." -ForegroundColor Yellow
az cosmosdb create `
    --name $cosmosDbName `
    --resource-group $ResourceGroupName `
    --kind MongoDB `
    --server-version 4.2 `
    --default-consistency-level Eventual `
    --locations regionName=$Location

Write-Host "Creating Cosmos DB database..." -ForegroundColor Yellow
az cosmosdb mongodb database create `
    --account-name $cosmosDbName `
    --resource-group $ResourceGroupName `
    --name procurement

Write-Host "Creating Cosmos DB collections..." -ForegroundColor Yellow
$collections = @("Vendordetails", "OTPs", "Followups", "ValidationResults", "BankingDetails", "Businessdetails", "ComplianceCertifications", "ContactDetails")
foreach ($collection in $collections) {
    az cosmosdb mongodb collection create `
        --account-name $cosmosDbName `
        --resource-group $ResourceGroupName `
        --database-name procurement `
        --name $collection `
        --shard-key "_id" `
        --throughput 400
}

Write-Host "Cosmos DB setup complete." -ForegroundColor Green
Write-Host ""

# Create Storage Account
Write-Host "Creating Storage Account..." -ForegroundColor Yellow
az storage account create `
    --name $storageAccountName `
    --resource-group $ResourceGroupName `
    --location $Location `
    --sku Standard_LRS

Write-Host "Creating storage containers..." -ForegroundColor Yellow
$storageKey = az storage account keys list --name $storageAccountName --resource-group $ResourceGroupName --query "[0].value" -o tsv
az storage container create --name documentloading --account-name $storageAccountName --account-key $storageKey
az storage container create --name vendor-reports --account-name $storageAccountName --account-key $storageKey

Write-Host "Storage Account setup complete." -ForegroundColor Green
Write-Host ""

# Create OpenAI (Note: May require approval)
Write-Host "Creating Azure OpenAI resource..." -ForegroundColor Yellow
Write-Host "NOTE: Azure OpenAI may require approval. Visit: https://aka.ms/oai/access" -ForegroundColor Yellow
az cognitiveservices account create `
    --name $openAiName `
    --resource-group $ResourceGroupName `
    --kind OpenAI `
    --sku S0 `
    --location $Location `
    --yes

Write-Host "Azure OpenAI resource created. You may need to deploy models separately." -ForegroundColor Green
Write-Host ""

# Create Document Intelligence
Write-Host "Creating Document Intelligence resource..." -ForegroundColor Yellow
az cognitiveservices account create `
    --name $docIntelName `
    --resource-group $ResourceGroupName `
    --kind FormRecognizer `
    --sku S0 `
    --location $Location

Write-Host "Document Intelligence setup complete." -ForegroundColor Green
Write-Host ""

# Create App Service Plan
Write-Host "Creating App Service Plan..." -ForegroundColor Yellow
az appservice plan create `
    --name vendor-onboarding-plan `
    --resource-group $ResourceGroupName `
    --sku B1 `
    --is-linux

# Create Web App
Write-Host "Creating Web App..." -ForegroundColor Yellow
az webapp create `
    --name $webAppName `
    --resource-group $ResourceGroupName `
    --plan vendor-onboarding-plan `
    --runtime "PYTHON:3.11"

Write-Host "Web App setup complete." -ForegroundColor Green
Write-Host ""

# Create Static Web App
Write-Host "Creating Static Web App..." -ForegroundColor Yellow
az staticwebapp create `
    --name $staticWebAppName `
    --resource-group $ResourceGroupName `
    --location $Location `
    --sku Free

Write-Host "Static Web App setup complete." -ForegroundColor Green
Write-Host ""

# Get connection strings and keys
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Resource Information" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$cosmosEndpoint = az cosmosdb show --name $cosmosDbName --resource-group $ResourceGroupName --query documentEndpoint -o tsv
$cosmosKey = az cosmosdb keys list --name $cosmosDbName --resource-group $ResourceGroupName --query primaryMasterKey -o tsv
$storageConnectionString = az storage account show-connection-string --name $storageAccountName --resource-group $ResourceGroupName --query connectionString -o tsv
$openAiEndpoint = az cognitiveservices account show --name $openAiName --resource-group $ResourceGroupName --query properties.endpoint -o tsv
$openAiKey = az cognitiveservices account keys list --name $openAiName --resource-group $ResourceGroupName --query key1 -o tsv
$docIntelEndpoint = az cognitiveservices account show --name $docIntelName --resource-group $ResourceGroupName --query properties.endpoint -o tsv
$docIntelKey = az cognitiveservices account keys list --name $docIntelName --resource-group $ResourceGroupName --query key1 -o tsv

Write-Host "Save these values for your pipeline variables:" -ForegroundColor Yellow
Write-Host ""
Write-Host "COSMOS_ENDPOINT=$cosmosEndpoint" -ForegroundColor White
Write-Host "COSMOS_KEY=$cosmosKey" -ForegroundColor White
Write-Host "AZURE_STORAGE_CONNECTION_STRING=$storageConnectionString" -ForegroundColor White
Write-Host "AZURE_OPENAI_ENDPOINT=$openAiEndpoint" -ForegroundColor White
Write-Host "AZURE_OPENAI_KEY=$openAiKey" -ForegroundColor White
Write-Host "AZURE_DOC_INTEL_ENDPOINT=$docIntelEndpoint" -ForegroundColor White
Write-Host "AZURE_DOC_INTEL_KEY=$docIntelKey" -ForegroundColor White
Write-Host "AZURE_WEBAPP_NAME=$webAppName" -ForegroundColor White
Write-Host "AZURE_STATIC_WEB_APP_NAME=$staticWebAppName" -ForegroundColor White
Write-Host ""

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Provisioning Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Copy the values above to Azure DevOps pipeline variables" -ForegroundColor White
Write-Host "2. Configure your pipelines using the YAML files" -ForegroundColor White
Write-Host "3. See: Cursor\docs\AZURE_DEVOPS_DEPLOYMENT.md" -ForegroundColor White

