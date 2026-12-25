// Lab: a storage account without a public door, and a probe that knocks from inside the network.
// Creates its own resource group. See modules/11-identity-and-security, Task 11.3.
targetScope = 'subscription'

@minLength(1)
@maxLength(40)
param environmentName string
param location string

@description('False first: the private endpoint exists, but names still point to the public address. Then true.')
param linkDns bool = false

var tags = { 'azd-env-name': environmentName, project: 'azure-ai-architect-kit', lab: 'private-network' }

resource rg 'Microsoft.Resources/resourceGroups@2024-03-01' = {
  name: 'rg-${environmentName}'
  location: location
  tags: tags
}

module lab 'lab.bicep' = {
  scope: rg
  name: 'private-network'
  params: {
    location: location
    tags: tags
    token: toLower(uniqueString(subscription().id, environmentName, location))
    linkDns: linkDns
  }
}

output AZURE_RESOURCE_GROUP string = rg.name
output STORAGE_HOST string = lab.outputs.storageHost
output PROBE_NAME string = lab.outputs.probeName
