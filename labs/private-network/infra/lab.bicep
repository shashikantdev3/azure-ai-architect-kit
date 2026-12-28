param location string
param tags object
@minLength(3)
param token string
param linkDns bool

var zoneName = 'privatelink.blob.${environment().suffixes.storage}'
var storageHost = '${storage.name}.blob.${environment().suffixes.storage}'

resource storage 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: 'st${token}'
  location: location
  tags: tags
  kind: 'StorageV2'
  sku: { name: 'Standard_LRS' }
  properties: {
    allowBlobPublicAccess: false
    allowSharedKeyAccess: false
    minimumTlsVersion: 'TLS1_2'
    publicNetworkAccess: 'Disabled' // the public door is locked for everyone, you included
  }
}

// Only the probe may talk to the private endpoint, and only on port 443.
resource nsg 'Microsoft.Network/networkSecurityGroups@2023-11-01' = {
  name: 'nsg-endpoints'
  location: location
  tags: tags
  properties: {
    securityRules: [
      {
        name: 'allow-probe'
        properties: {
          priority: 100
          direction: 'Inbound'
          access: 'Allow'
          protocol: 'Tcp'
          sourceAddressPrefix: '10.50.1.0/24'
          sourcePortRange: '*'
          destinationAddressPrefix: '*'
          destinationPortRange: '443'
        }
      }
      {
        name: 'deny-all-other'
        properties: {
          priority: 4000
          direction: 'Inbound'
          access: 'Deny'
          protocol: '*'
          sourceAddressPrefix: '*'
          sourcePortRange: '*'
          destinationAddressPrefix: '*'
          destinationPortRange: '*'
        }
      }
    ]
  }
}

resource vnet 'Microsoft.Network/virtualNetworks@2023-11-01' = {
  name: 'vnet-lab'
  location: location
  tags: tags
  properties: {
    addressSpace: { addressPrefixes: ['10.50.0.0/16'] }
    subnets: [
      {
        name: 'snet-probe'
        properties: {
          addressPrefix: '10.50.1.0/24'
          delegations: [
            {
              name: 'container-instances'
              properties: { serviceName: 'Microsoft.ContainerInstance/containerGroups' }
            }
          ]
        }
      }
      {
        name: 'snet-endpoints'
        properties: {
          addressPrefix: '10.50.2.0/24'
          networkSecurityGroup: { id: nsg.id }
          privateEndpointNetworkPolicies: 'NetworkSecurityGroupEnabled' // without this the rules are ignored
        }
      }
    ]
  }
  resource probeSubnet 'subnets' existing = { name: 'snet-probe' }
  resource endpointSubnet 'subnets' existing = { name: 'snet-endpoints' }
}

resource endpoint 'Microsoft.Network/privateEndpoints@2023-11-01' = {
  name: 'pe-storage'
  location: location
  tags: tags
  properties: {
    subnet: { id: vnet::endpointSubnet.id }
    privateLinkServiceConnections: [
      { name: 'blob', properties: { privateLinkServiceId: storage.id, groupIds: ['blob'] } }
    ]
  }
}

resource zone 'Microsoft.Network/privateDnsZones@2020-06-01' = {
  name: zoneName
  location: 'global'
  tags: tags
}

// Writes the private address of the endpoint into the zone.
resource zoneGroup 'Microsoft.Network/privateEndpoints/privateDnsZoneGroups@2023-11-01' = {
  parent: endpoint
  name: 'default'
  properties: {
    privateDnsZoneConfigs: [{ name: 'blob', properties: { privateDnsZoneId: zone.id } }]
  }
}

// The step people forget: a zone answers only the networks it is linked to.
resource link 'Microsoft.Network/privateDnsZones/virtualNetworkLinks@2020-06-01' = if (linkDns) {
  parent: zone
  name: 'link-lab'
  location: 'global'
  tags: tags
  properties: { registrationEnabled: false, virtualNetwork: { id: vnet.id } }
}

// Runs once for a few seconds, writes three lines to its log, and stops. The two names keep both logs.
resource probe 'Microsoft.ContainerInstance/containerGroups@2023-05-01' = {
  name: linkDns ? 'probe-with-dns' : 'probe-without-dns'
  location: location
  tags: tags
  properties: {
    osType: 'Linux'
    restartPolicy: 'Never'
    subnetIds: [{ id: vnet::probeSubnet.id }]
    dnsConfig: { nameServers: ['168.63.129.16'] } // Azure DNS: container groups do not inherit DNS from the network
    containers: [
      {
        name: 'probe'
        properties: {
          // Azure Linux 3.0 with Python 3.12, from Microsoft's own registry
          image: 'mcr.microsoft.com/azurelinux/base/python@sha256:1c2474330800aa8e2d29a823d4efbf55100360284a5823dd5fd74a14c10d6c37'
          command: ['python3', '-c', loadTextContent('../probe.py'), storageHost]
          resources: { requests: { cpu: 1, memoryInGB: 1 } }
        }
      }
    ]
  }
  dependsOn: [zoneGroup, link]
}

output storageHost string = storageHost
output probeName string = probe.name
