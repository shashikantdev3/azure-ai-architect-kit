param location string
param tags object

@minLength(3)
param token string
param tokensPerMinute int
param tokenAudience string

var openAiUserRoleId = '5e0bd9bd-7b93-4f28-af87-19fc36ad61bd' // Cognitive Services OpenAI User
var modelUrl = 'https://${foundry.name}.openai.azure.com/openai/v1'

resource foundry 'Microsoft.CognitiveServices/accounts@2025-06-01' = {
  name: 'ai-gw-${token}'
  location: location
  tags: tags
  kind: 'AIServices'
  sku: { name: 'S0' }
  properties: {
    customSubDomainName: 'ai-gw-${token}'
    disableLocalAuth: true // no keys: only the gateway's identity gets in
    publicNetworkAccess: 'Enabled'
  }
}

resource chat 'Microsoft.CognitiveServices/accounts/deployments@2025-06-01' = {
  parent: foundry
  name: 'chat'
  sku: { name: 'GlobalStandard', capacity: 10 }
  properties: {
    model: { format: 'OpenAI', name: 'gpt-5.4-mini' }
  }
}

resource gateway 'Microsoft.ApiManagement/service@2024-05-01' = {
  name: 'apim-${token}'
  location: location
  tags: tags
  sku: { name: 'BasicV2', capacity: 1 }
  identity: { type: 'SystemAssigned' }
  properties: {
    publisherName: 'Fernhollow AI platform team'
    publisherEmail: 'platform@example.com'
  }
}

resource gatewayMayCallModels 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  scope: foundry
  name: guid(foundry.id, gateway.id, openAiUserRoleId)
  properties: {
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', openAiUserRoleId)
    principalId: gateway.identity.principalId
    principalType: 'ServicePrincipal'
  }
}

resource api 'Microsoft.ApiManagement/service/apis@2024-05-01' = {
  parent: gateway
  name: 'models'
  properties: {
    displayName: 'Fernhollow models'
    path: 'openai/v1'
    protocols: ['https']
    serviceUrl: modelUrl
    subscriptionRequired: true
    subscriptionKeyParameterNames: { header: 'team-key', query: 'subscription-key' }
  }

  resource chatCompletions 'operations' = {
    name: 'chat-completions'
    properties: { displayName: 'Chat completions', method: 'POST', urlTemplate: '/chat/completions' }
  }

  resource policy 'policies' = {
    name: 'policy'
    properties: {
      format: 'rawxml'
      value: replace(
        replace(loadTextContent('policy.xml'), '__TPM__', string(tokensPerMinute)),
        '__AUDIENCE__',
        tokenAudience
      )
    }
  }
}

// One subscription (one key) for each team. The policy counts tokens for each subscription.
resource teams 'Microsoft.ApiManagement/service/subscriptions@2024-05-01' = [
  for team in ['team-a', 'team-b']: {
    parent: gateway
    name: team
    properties: { displayName: team, scope: api.id, state: 'active' }
  }
]

output gatewayUrl string = '${gateway.properties.gatewayUrl}/openai/v1'
output gatewayName string = gateway.name
