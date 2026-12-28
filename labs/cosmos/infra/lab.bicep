param location string
param tags object

@minLength(3)
param token string
param principalId string
param freeTier bool

resource account 'Microsoft.DocumentDB/databaseAccounts@2024-11-15' = {
  name: 'cosmos-${token}'
  location: location
  tags: tags
  kind: 'GlobalDocumentDB'
  properties: {
    databaseAccountOfferType: 'Standard'
    enableFreeTier: freeTier
    disableLocalAuth: true // no keys
    minimalTlsVersion: 'Tls12'
    capacity: { totalThroughputLimit: 1000 } // the free amount; a mistake cannot cost more
    consistencyPolicy: { defaultConsistencyLevel: 'Session' }
    locations: [{ locationName: location, failoverPriority: 0, isZoneRedundant: false }]
  }

  resource database 'sqlDatabases' = {
    name: 'fleet'
    properties: { resource: { id: 'fleet' } }

    resource container 'containers' = {
      name: 'turbines'
      properties: {
        options: { throughput: 400 }
        resource: {
          id: 'turbines'
          // The most important decision here, and it cannot be changed later.
          partitionKey: { kind: 'Hash', version: 2, paths: ['/site'] }
        }
      }
    }
  }

  // Cosmos DB has its own data roles. "Owner" on the subscription cannot read a single record.
  resource youMayReadAndWrite 'sqlRoleAssignments' = {
    name: guid(account.id, principalId, 'data-contributor')
    properties: {
      principalId: principalId
      roleDefinitionId: '${account.id}/sqlRoleDefinitions/00000000-0000-0000-0000-000000000002'
      scope: account.id
    }
  }
}

output endpoint string = 'https://${account.name}.documents.azure.com'
