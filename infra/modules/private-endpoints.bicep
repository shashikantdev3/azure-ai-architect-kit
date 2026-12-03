// Secure profile only: private endpoints for AI Search and Foundry (skipped for existing resources).

param location string
param tags object
param token string
param subnetId string
param searchId string
param searchZoneId string
param foundryId string
param foundryZoneIds array

resource searchEndpoint 'Microsoft.Network/privateEndpoints@2023-11-01' = if (!empty(searchId)) {
  name: 'pe-srch-${token}'
  location: location
  tags: tags
  properties: {
    subnet: {
      id: subnetId
    }
    privateLinkServiceConnections: [
      {
        name: 'search'
        properties: {
          privateLinkServiceId: searchId
          groupIds: [
            'searchService'
          ]
        }
      }
    ]
  }
}

resource searchDns 'Microsoft.Network/privateEndpoints/privateDnsZoneGroups@2023-11-01' = if (!empty(searchId)) {
  parent: searchEndpoint
  name: 'default'
  properties: {
    privateDnsZoneConfigs: [
      {
        name: 'search'
        properties: {
          privateDnsZoneId: searchZoneId
        }
      }
    ]
  }
}

resource foundryEndpoint 'Microsoft.Network/privateEndpoints@2023-11-01' = if (!empty(foundryId)) {
  name: 'pe-ai-${token}'
  location: location
  tags: tags
  properties: {
    subnet: {
      id: subnetId
    }
    privateLinkServiceConnections: [
      {
        name: 'foundry'
        properties: {
          privateLinkServiceId: foundryId
          groupIds: [
            'account'
          ]
        }
      }
    ]
  }
}

resource foundryDns 'Microsoft.Network/privateEndpoints/privateDnsZoneGroups@2023-11-01' = if (!empty(foundryId)) {
  parent: foundryEndpoint
  name: 'default'
  properties: {
    privateDnsZoneConfigs: [
      for (zoneId, i) in foundryZoneIds: {
        name: 'foundry-${i}'
        properties: {
          privateDnsZoneId: zoneId
        }
      }
    ]
  }
}
