# === CRITICAL: NO HARDCODED VALUES ===
 
# Azure Cosmos DB
COSMOS_ENDPOINT=https://techtribe-cosmosdb.documents.azure.com:443/
COSMOS_KEY=EYOnYKqgZQoRADhMw47gJktoFQcca3g4VgxWnvF7husiirjEANdthoOENeCZCPf8qhIbHZRu4h4ZACDb7HtYKw==
COSMOS_DATABASE=procurement
COSMOS_CONTAINER_BankingDetails=BankingDetails
COSMOS_CONTAINER_Businessdetails=Businessdetails
COSMOS_CONTAINER_ComplianceCertifications=ComplianceCertifications
COSMOS_CONTAINER_ContactDetails=ContactDetails
COSMOS_CONTAINER_Vendordetails=Vendordetails
 
# Azure OpenAI
AZURE_OPENAI_ENDPOINT=https://hackathon2025openaiendpoint.openai.azure.com/openai/v1/chat/completions
AZURE_OPENAI_KEY=3ldAlGd6QGxlLzbjVgtUs9XMG7mrOYnyqKVOuLGSF4fhqMwIEPyIJQQJ99BKAC1i4TkXJ3w3AAABACOGtEKx
AZURE_OPENAI_DEPLOYMENT_GPT4=gpt-4o-mini
AZURE_OPENAI_API_VERSION=2024-08-01-preview
 
# Azure Document Intelligence
AZURE_DOC_INTEL_ENDPOINT=https://hackathon2025documentintelligence.cognitiveservices.azure.com/
AZURE_DOC_INTEL_KEY=67GLiMYpH6SkNL7hJm7x5wjbN2p0MmNoBX7b6KytUSBwT3MlzxWBJQQJ99BKAC1i4TkXJ3w3AAALACOGB52A
 
# Azure Blob Storage
AZURE_STORAGE_CONNECTION_STRING=DefaultEndpointsProtocol=https;AccountName=techtribesa;AccountKey=bhTBbG9PnrphC0G5rDbFBxvLZBJd/TFeANV3ZrZK7sb8QuaBZnvSh3OrvTjJqfFMSNjJ9pruruuE+ASt/s+4sw==;EndpointSuffix=core.windows.net
AZURE_STORAGE_CONTAINER_DOCUMENTS=documentloading
AZURE_STORAGE_CONTAINER_VENDORS=vendor-reports
 
# Azure Communication Services (Email)
AZURE_COMMUNICATION_CONNECTION_STRING=https://techtribecommunicationservices.unitedstates.communication.azure.com/;accesskey=1QZIO9hiNlxGA7YuWqISrYmJ5wU3FhedjjF1qqxXWhE2dAyRkUUaJQQJ99BKACULyCpunoxIAAAAAZCSnTpk
AZURE_COMMUNICATION_SENDER_EMAIL=donotreply@d5f104c8-8941-4788-b2f9-f86c3fb10485.azurecomm.net
 
# Application Security
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=480
OTP_EXPIRY_MINUTES=10
OTP_LENGTH=6
 
# AGNO AgentOS
AGNO_RUNTIME_MODE=production
AGNO_LOG_LEVEL=INFO
AGNO_AGENT_TIMEOUT_SECONDS=120
 
# Rate Limiting
OTP_RATE_LIMIT_PER_EMAIL=5
OTP_RATE_LIMIT_WINDOW_HOURS=1
 
# LLM Guardrails
LLM_MAX_TOKENS=4000
LLM_TEMPERATURE=0.3
LLM_AUTO_SEND_CONFIDENCE_THRESHOLD=0.85
LLM_MONTHLY_TOKEN_LIMIT=1000000
 
# Application Settings
FRONTEND_URL=http://localhost:3000
BACKEND_URL=http://localhost:8000
ENVIRONMENT=development
LOG_LEVEL=DEBUG