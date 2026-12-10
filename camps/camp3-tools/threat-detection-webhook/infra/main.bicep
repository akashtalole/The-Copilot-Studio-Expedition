// Camp 3: runtime threat-detection webhook for Copilot Studio.
// Azure Functions (Flex Consumption, Python) + Application Insights + Entra ID (Easy Auth).
targetScope = 'resourceGroup'

@minLength(1)
@maxLength(40)
@description('azd environment name, used to derive resource names.')
param environmentName string

@description('Azure region. Choose one that supports Flex Consumption.')
param location string = resourceGroup().location

@description('Client ID of the Entra app registration that represents this API. Leave empty to deploy without Easy Auth (lab only).')
param entraAppClientId string = ''

@description('Accepted token audience, normally the Application ID URI exposed by the app registration.')
param entraAllowedAudience string = ''

@description('Comma-separated app IDs allowed to call the webhook (the app configured in Power Platform admin center).')
param allowedCallerAppIds string = ''

@description('Comma-separated email domains that outbound tools may send to.')
param allowedEmailDomains string = 'summitline.example'

@allowed([ 'enforce', 'monitor' ])
@description('Start in monitor mode to see what would be blocked before enforcing.')
param enforcementMode string = 'enforce'

@description('Optional policy-as-code document (see policies/expedition-policy.json). Overrides individual settings.')
param policyJson string = ''

var token = toLower(uniqueString(subscription().id, resourceGroup().id, environmentName))
var tags = { 'azd-env-name': environmentName, workshop: 'copilot-studio-expedition' }
var deploymentContainer = 'app-package'

resource identity 'Microsoft.ManagedIdentity/userAssignedIdentities@2023-01-31' = {
  name: 'id-ctd-${token}'
  location: location
  tags: tags
}

resource logs 'Microsoft.OperationalInsights/workspaces@2023-09-01' = {
  name: 'log-ctd-${token}'
  location: location
  tags: tags
  properties: {
    sku: { name: 'PerGB2018' }
    retentionInDays: 30
  }
}

resource appInsights 'Microsoft.Insights/components@2020-02-02' = {
  name: 'appi-ctd-${token}'
  location: location
  tags: tags
  kind: 'web'
  properties: {
    Application_Type: 'web'
    WorkspaceResourceId: logs.id
    DisableLocalAuth: true
  }
}

resource storage 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: 'stctd${take(token, 18)}'
  location: location
  tags: tags
  kind: 'StorageV2'
  sku: { name: 'Standard_LRS' }
  properties: {
    allowBlobPublicAccess: false
    allowSharedKeyAccess: false
    minimumTlsVersion: 'TLS1_2'
    supportsHttpsTrafficOnly: true
  }
}

resource blobService 'Microsoft.Storage/storageAccounts/blobServices@2023-05-01' = {
  parent: storage
  name: 'default'
}

resource container 'Microsoft.Storage/storageAccounts/blobServices/containers@2023-05-01' = {
  parent: blobService
  name: deploymentContainer
}

// Storage Blob Data Owner for the function's identity (deployment package + host storage).
resource blobOwner 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(storage.id, identity.id, 'b7e6dc6d-f1e8-4753-8033-0f276bb0955b')
  scope: storage
  properties: {
    principalId: identity.properties.principalId
    principalType: 'ServicePrincipal'
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', 'b7e6dc6d-f1e8-4753-8033-0f276bb0955b')
  }
}

// Monitoring Metrics Publisher so the function can write telemetry with Entra auth.
resource metricsPublisher 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(appInsights.id, identity.id, '3913510d-42f4-4e42-8a64-420c390055eb')
  scope: appInsights
  properties: {
    principalId: identity.properties.principalId
    principalType: 'ServicePrincipal'
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', '3913510d-42f4-4e42-8a64-420c390055eb')
  }
}

resource plan 'Microsoft.Web/serverfarms@2024-04-01' = {
  name: 'plan-ctd-${token}'
  location: location
  tags: tags
  kind: 'functionapp'
  sku: { name: 'FC1', tier: 'FlexConsumption' }
  properties: { reserved: true }
}

resource site 'Microsoft.Web/sites@2024-04-01' = {
  name: 'func-ctd-${token}'
  location: location
  tags: union(tags, { 'azd-service-name': 'webhook' })
  kind: 'functionapp,linux'
  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: { '${identity.id}': {} }
  }
  properties: {
    serverFarmId: plan.id
    httpsOnly: true
    siteConfig: {
      minTlsVersion: '1.2'
      ftpsState: 'Disabled'
      appSettings: [
        { name: 'AzureWebJobsStorage__accountName', value: storage.name }
        { name: 'AzureWebJobsStorage__credential', value: 'managedidentity' }
        { name: 'AzureWebJobsStorage__clientId', value: identity.properties.clientId }
        { name: 'APPLICATIONINSIGHTS_CONNECTION_STRING', value: appInsights.properties.ConnectionString }
        { name: 'APPLICATIONINSIGHTS_AUTHENTICATION_STRING', value: 'ClientId=${identity.properties.clientId};Authorization=AAD' }
        { name: 'ALLOWED_CALLER_APP_IDS', value: allowedCallerAppIds }
        { name: 'ALLOWED_EMAIL_DOMAINS', value: allowedEmailDomains }
        { name: 'ALLOWED_URL_DOMAINS', value: '${allowedEmailDomains},aka.ms,microsoft.com' }
        { name: 'BLOCKED_TOOLS', value: '' }
        { name: 'MAX_SIDE_EFFECTS_PER_CONVERSATION', value: '10' }
        { name: 'RATE_WINDOW_SECONDS', value: '600' }
        { name: 'TOOL_MANIFEST_JSON', value: '' }
        { name: 'STRICT_TOOL_MANIFEST', value: 'false' }
        { name: 'DELEGATED_WRITE_ALLOWLIST', value: '' }
        { name: 'TRIGGER_WRITE_ALLOWLIST', value: '' }
        { name: 'ENFORCEMENT_MODE', value: enforcementMode }
        { name: 'MONITOR_RULES', value: '' }
        { name: 'POLICY_JSON', value: policyJson }
      ]
    }
    functionAppConfig: {
      deployment: {
        storage: {
          type: 'blobContainer'
          value: '${storage.properties.primaryEndpoints.blob}${deploymentContainer}'
          authentication: {
            type: 'UserAssignedIdentity'
            userAssignedIdentityResourceId: identity.id
          }
        }
      }
      scaleAndConcurrency: {
        maximumInstanceCount: 40
        instanceMemoryMB: 2048
      }
      runtime: { name: 'python', version: '3.11' }
    }
  }
  dependsOn: [ blobOwner ]
}

// App Service Authentication (Easy Auth): reject any request without a valid Entra token.
resource auth 'Microsoft.Web/sites/config@2024-04-01' = if (!empty(entraAppClientId)) {
  parent: site
  name: 'authsettingsV2'
  properties: {
    platform: { enabled: true }
    globalValidation: {
      requireAuthentication: true
      unauthenticatedClientAction: 'Return401'
    }
    identityProviders: {
      azureActiveDirectory: {
        enabled: true
        registration: {
          clientId: entraAppClientId
          openIdIssuer: '${environment().authentication.loginEndpoint}${tenant().tenantId}/v2.0'
        }
        validation: {
          allowedAudiences: empty(entraAllowedAudience) ? [ entraAppClientId ] : [ entraAllowedAudience, entraAppClientId ]
        }
      }
    }
  }
}

output AZURE_FUNCTION_APP_NAME string = site.name
output THREAT_DETECTION_ENDPOINT string = 'https://${site.properties.defaultHostName}/api'
output APPLICATIONINSIGHTS_NAME string = appInsights.name
output LOG_ANALYTICS_WORKSPACE_NAME string = logs.name
