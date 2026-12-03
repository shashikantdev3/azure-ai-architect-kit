// Azure AI Search (Foundry IQ). Keys are off; apps and people use Entra ID roles.
// The index itself is created by code (src/fernhollow/retrieval.py), not here.

param location string
param tags object
param token string

@allowed([
  'free'
  'basic'
  'standard'
  'standard2'
  'standard3'
])
param sku string

param replicaCount int = 1
param partitionCount int = 1

@allowed([
  'Enabled'
  'Disabled'
])
param publicNetworkAccess string

resource search 'Microsoft.Search/searchServices@2023-11-01' = {
  name: 'srch-${token}'
  location: location
  tags: tags
  sku: {
    name: sku
  }
  properties: union(
    {
      replicaCount: replicaCount
      partitionCount: partitionCount
      hostingMode: 'default'
      disableLocalAuth: true
      publicNetworkAccess: toLower(publicNetworkAccess)
    },
    // Semantic ranker plan. Left out on Free, where the docs and pricing page disagree.
    sku == 'free' ? {} : { semanticSearch: 'free' }
  )
}

output id string = search.id
output name string = search.name
output endpoint string = 'https://${search.name}.search.windows.net'
