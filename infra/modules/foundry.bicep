// Microsoft Foundry resource (kind AIServices) with one project and two model deployments.
// Key-based auth is turned off: every caller signs in with Microsoft Entra ID.

param location string
param tags object
param token string

@allowed([
  'Enabled'
  'Disabled'
])
param publicNetworkAccess string

param chatDeploymentName string
param chatDeploymentType string
param chatModelName string
param chatModelVersion string
param chatCapacity int
param embeddingDeploymentName string
param embeddingDeploymentType string
param embeddingModelName string
param embeddingModelVersion string
param embeddingCapacity int

var name = 'ai-${token}'

resource account 'Microsoft.CognitiveServices/accounts@2025-06-01' = {
  name: name
  location: location
  tags: tags
  kind: 'AIServices'
  sku: {
    name: 'S0'
  }
  identity: {
    type: 'SystemAssigned'
  }
  properties: {
    customSubDomainName: name
    allowProjectManagement: true
    disableLocalAuth: true
    publicNetworkAccess: publicNetworkAccess
    networkAcls: {
      defaultAction: publicNetworkAccess == 'Enabled' ? 'Allow' : 'Deny'
    }
  }
}

resource project 'Microsoft.CognitiveServices/accounts/projects@2025-06-01' = {
  parent: account
  name: 'fernhollow'
  location: location
  tags: tags
  identity: {
    type: 'SystemAssigned'
  }
  properties: {
    displayName: 'Fernhollow Assist'
    description: 'Reference solution for the Azure AI Architect Kit (synthetic data).'
  }
}

resource chat 'Microsoft.CognitiveServices/accounts/deployments@2025-06-01' = {
  parent: account
  name: chatDeploymentName
  sku: {
    name: chatDeploymentType
    capacity: chatCapacity
  }
  properties: {
    model: union(
      {
        format: 'OpenAI'
        name: chatModelName
      },
      empty(chatModelVersion) ? {} : { version: chatModelVersion }
    )
    versionUpgradeOption: 'OnceNewDefaultVersionAvailable'
  }
}

// Deployments on one account must be created one after the other.
resource embedding 'Microsoft.CognitiveServices/accounts/deployments@2025-06-01' = {
  parent: account
  name: embeddingDeploymentName
  sku: {
    name: embeddingDeploymentType
    capacity: embeddingCapacity
  }
  properties: {
    model: {
      format: 'OpenAI'
      name: embeddingModelName
      version: embeddingModelVersion
    }
  }
  dependsOn: [
    chat
  ]
}

output id string = account.id
output name string = account.name
output openAiEndpoint string = 'https://${name}.openai.azure.com'
output projectEndpoint string = 'https://${name}.services.ai.azure.com/api/projects/${project.name}'
