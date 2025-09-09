#!/bin/bash

# This is the final, most resilient deployment script for Luanch Local LLC.
# It automatically finds an available Azure region and uses valid names for all resources.

# --- Configuration ---
RESOURCE_GROUP="LuanchLocalRG"
# FIXED: Removed the dash from the ACR name to comply with Azure naming rules.
ACR_NAME="luanchlocalacr$(openssl rand -hex 4)" 
POSTGRES_SERVER_NAME="luanchlocal-pg-$(openssl rand -hex 4)"
REDIS_NAME="luanchlocal-redis-$(openssl rand -hex 4)"
BACKEND_APP_SERVICE_PLAN="luanchlocal-backend-plan"
BACKEND_APP_SERVICE_NAME="luanchlocal-backend-app-$(openssl rand -hex 4)"
FRONTEND_APP_SERVICE_PLAN="luanchlocal-frontend-plan"
FRONTEND_APP_SERVICE_NAME="luanchlocal-frontend-app-$(openssl rand -hex 4)"
POSTGRES_ADMIN_USER="postgresadmin"

CANDIDATE_LOCATIONS=("westus3" "westus2" "centralus" "westeurope" "northeurope" "uksouth")

POSTGRES_ADMIN_PASSWORD=$(openssl rand -base64 16 | tr -dc 'a-zA-Z0-9' | head -c12)
SUCCESSFUL_LOCATION=""

# --- Script Start ---
echo "🚀 Starting Final Intelligent Azure infrastructure deployment..."
set -e # Exit immediately if a command exits with a non-zero status.

# --- 1. Find an Available Location ---
echo "Searching for an available Azure region..."
for location in "${CANDIDATE_LOCATIONS[@]}"; do
    echo "  -> Trying location: $location..."
    if az postgres flexible-server create --name "$POSTGRES_SERVER_NAME" --resource-group "$RESOURCE_GROUP" --location "$location" --admin-user "$POSTGRES_ADMIN_USER" --admin-password "$POSTGRES_ADMIN_PASSWORD" --sku-name "Standard_B1ms" --tier "Burstable" --yes 2>/dev/null; then
        SUCCESSFUL_LOCATION=$location
        echo "✅ Success! Found available location: $SUCCESSFUL_LOCATION"
        break
    else
        echo "  -- Location '$location' is restricted. Trying next..."
        az group delete --name "$RESOURCE_GROUP" --yes 2>/dev/null || true
    fi
done

if [ -z "$SUCCESSFUL_LOCATION" ]; then
    echo "❌ Critical Error: Could not find an available Azure region. Please try again later or add more regions to the script."
    exit 1
fi

LOCATION=$SUCCESSFUL_LOCATION

# --- 2. Resource Group ---
echo "Confirming Resource Group: $RESOURCE_GROUP in location $LOCATION..."
if ! az group show --name "$RESOURCE_GROUP" &>/dev/null; then
    az group create --name "$RESOURCE_GROUP" --location "$LOCATION"
fi
echo "☑️ Resource Group is ready."

# --- 3. Azure Container Registry (ACR) ---
echo "Creating Azure Container Registry..."
az acr create --resource-group "$RESOURCE_GROUP" --name "$ACR_NAME" --sku Basic --admin-enabled true --location "$LOCATION"
echo "✅ ACR created."

# --- 4. PostgreSQL Database ---
echo "Creating Database within the server..."
az postgres flexible-server db create --resource-group "$RESOURCE_GROUP" --server-name "$POSTGRES_SERVER_NAME" --database-name "viralis_ai"
echo "✅ Database created."

# --- 5. Azure Cache for Redis ---
echo "Creating Azure Cache for Redis..."
az redis create --name "$REDIS_NAME" --resource-group "$RESOURCE_GROUP" --location "$LOCATION" --sku "Basic" --vm-size "c0"
echo "✅ Redis Cache created."

# --- 6. App Service Plans ---
echo "Creating App Service Plans..."
az appservice plan create --name "$BACKEND_APP_SERVICE_PLAN" --resource-group "$RESOURCE_GROUP" --sku F1 --is-linux --location "$LOCATION"
az appservice plan create --name "$FRONTEND_APP_SERVICE_PLAN" --resource-group "$RESOURCE_GROUP" --sku F1 --is-linux --location "$LOCATION"
echo "✅ App Service Plans created."

# --- 7. App Services ---
echo "Creating App Services..."
az webapp create --resource-group "$RESOURCE_GROUP" --plan "$BACKEND_APP_SERVICE_PLAN" --name "$BACKEND_APP_SERVICE_NAME" --deployment-container-image-name "mcr.microsoft.com/appsvc/starter-python:latest"
az webapp create --resource-group "$RESOURCE_GROUP" --plan "$FRONTEND_APP_SERVICE_PLAN" --name "$FRONTEND_APP_SERVICE_NAME" --deployment-container-image-name "mcr.microsoft.com/appsvc/starter-nginx:latest"
echo "✅ App Services created."

# --- 8. Final Output ---
ACR_LOGIN_SERVER=$(az acr show --name "$ACR_NAME" --query "loginServer" -o tsv)
POSTGRES_HOST="$POSTGRES_SERVER_NAME.postgres.database.azure.com"
DATABASE_URL="postgresql+asyncpg://$POSTGRES_ADMIN_USER:$POSTGRES_ADMIN_PASSWORD@$POSTGRES_HOST/viralis_ai"
REDIS_HOST=$(az redis show --name "$REDIS_NAME" --resource-group "$RESOURCE_GROUP" --query "hostName" -o tsv)
REDIS_PORT=$(az redis show --name "$REDIS_NAME" --resource-group "$RESOURCE_GROUP" --query "sslPort" -o tsv)
REDIS_KEY=$(az redis list-keys --name "$REDIS_NAME" --resource-group "$RESOURCE_GROUP" --query "primaryKey" -o tsv)
REDIS_URL="rediss://:$REDIS_KEY@$REDIS_HOST:$REDIS_PORT"

echo ""
echo "------------------------------------------------------------------"
echo "✅✅✅ Luanch Local Infrastructure Deployment Complete! ✅✅✅"
echo "------------------------------------------------------------------"
echo "Deployed all resources to region: $SUCCESSFUL_LOCATION"
echo ""
echo "Please update your GitHub Secrets and Azure App Service Configuration with these values:"
echo ""
echo "--- PostgreSQL Database ---"
echo "DATABASE_URL: $DATABASE_URL"
echo ""
echo "--- Redis Cache ---"
echo "REDIS_URL: $REDIS_URL"
echo ""
echo "--- Azure Container Registry ---"
echo "ACR_LOGIN_SERVER: $ACR_LOGIN_SERVER"
echo "ACR_NAME: $ACR_NAME"
echo ""
echo "--- App Service URLs (will be active after first deployment) ---"
echo "Backend URL: https://$BACKEND_APP_SERVICE_NAME.azurewebsites.net"
echo "Frontend URL: https://$FRONTEND_APP_SERVICE_NAME.azurewebsites.net"
echo ""
