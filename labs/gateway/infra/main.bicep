// Lab: Azure API Management in front of one model deployment, with a token limit per team.
// Creates its own resource group. See modules/12-ai-gateway-and-cost, Task 12.4.
targetScope = 'subscription'

@minLength(1)
@maxLength(40)
param environmentName string
param location string

@description('Low on purpose, so that you see the limit after a few questions.')
param tokensPerMinute int = 1000

@description('Who the gateway\'s sign-in token is for. Change it only if the gateway gets a 401 from the model.')
param tokenAudience string = 'https://cognitiveservices.azure.com'

var tags = { 'azd-env-name': environmentName, project: 'azure-ai-architect-kit', lab: 'gateway' }

resource rg 'Microsoft.Resources/resourceGroups@2024-03-01' = {
  name: 'rg-${environmentName}'
  location: location
  tags: tags
}

module lab 'lab.bicep' = {
  scope: rg
  name: 'gateway'
  params: {
    location: location
    tags: tags
    token: toLower(uniqueString(subscription().id, environmentName, location))
    tokensPerMinute: tokensPerMinute
    tokenAudience: tokenAudience
  }
}

output AZURE_RESOURCE_GROUP string = rg.name
output GATEWAY_URL string = lab.outputs.gatewayUrl
output GATEWAY_NAME string = lab.outputs.gatewayName
