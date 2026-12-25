// Lab: Azure Cosmos DB for turbine records, with sign-in by Entra ID only.
// Creates its own resource group. See modules/14-data-for-ai, Task 14.4.
targetScope = 'subscription'

@minLength(1)
@maxLength(40)
param environmentName string
param location string

@description('You. azd fills this in.')
param principalId string

@description('One free account per subscription, and only at creation. False costs about 0.77 USD a day.')
param freeTier bool = true

var tags = { 'azd-env-name': environmentName, project: 'azure-ai-architect-kit', lab: 'cosmos' }

resource rg 'Microsoft.Resources/resourceGroups@2024-03-01' = {
  name: 'rg-${environmentName}'
  location: location
  tags: tags
}

module lab 'lab.bicep' = {
  scope: rg
  name: 'cosmos'
  params: {
    location: location
    tags: tags
    token: toLower(uniqueString(subscription().id, environmentName, location))
    principalId: principalId
    freeTier: freeTier
  }
}

output AZURE_RESOURCE_GROUP string = rg.name
output COSMOS_ENDPOINT string = lab.outputs.endpoint
