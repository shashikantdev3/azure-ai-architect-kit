// The API on Azure Container Apps, its registry and its managed identity.
// azd builds the image in the registry (remoteBuild) and points the app at it.

param location string
param tags object

@description('Unique suffix for names (13 characters from uniqueString).')
@minLength(3)
param token string

param logAnalyticsName string
param envVars array

@description('Subnet for a VNet-integrated environment (secure profile). Empty for no VNet.')
param infrastructureSubnetId string = ''

param minReplicas int = 0
param maxReplicas int = 2

@description('CPU cores as a string, for example 0.5')
param cpu string = '0.5'
param memory string = '1Gi'

@description('True after the first azd deploy, so re-provisioning keeps the current image.')
param apiExists bool = false

var acrPullRoleId = '7f951dda-4ed3-4680-a7ca-43fe172d538d'
var appName = 'ca-api-${token}'
// In Azure the app signs in with its managed identity and tries nothing else.
var identityVars = [{ name: 'AZURE_TOKEN_CREDENTIALS', value: 'ManagedIdentityCredential' }]
// Shown only until the first 'azd deploy'. Pinned by digest, so it cannot change under you.
var placeholderImage = 'mcr.microsoft.com/azuredocs/containerapps-helloworld@sha256:e9b3e7c34664c7cffd7144864b0e4eec369bfde80068f9095dc63b37058bec48'

resource identity 'Microsoft.ManagedIdentity/userAssignedIdentities@2023-01-31' = {
  name: 'id-api-${token}'
  location: location
  tags: tags
}

resource registry 'Microsoft.ContainerRegistry/registries@2025-11-01' = {
  name: 'cr${token}'
  location: location
  tags: tags
  sku: {
    name: 'Basic'
  }
  properties: {
    adminUserEnabled: false
    // The AcrPull role below works in this mode only, so do not depend on the default.
    roleAssignmentMode: 'LegacyRegistryPermissions'
  }
}

resource acrPull 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  scope: registry
  name: guid(registry.id, identity.id, acrPullRoleId)
  properties: {
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', acrPullRoleId)
    principalId: identity.properties.principalId
    principalType: 'ServicePrincipal'
  }
}

resource logs 'Microsoft.OperationalInsights/workspaces@2023-09-01' existing = {
  name: logAnalyticsName
}

resource environment 'Microsoft.App/managedEnvironments@2024-03-01' = {
  name: 'cae-${token}'
  location: location
  tags: tags
  properties: union(
    {
      appLogsConfiguration: {
        destination: 'log-analytics'
        logAnalyticsConfiguration: {
          customerId: logs.properties.customerId
          sharedKey: logs.listKeys().primarySharedKey
        }
      }
      workloadProfiles: [
        {
          name: 'Consumption'
          workloadProfileType: 'Consumption'
        }
      ]
    },
    empty(infrastructureSubnetId)
      ? {}
      : {
          vnetConfiguration: {
            infrastructureSubnetId: infrastructureSubnetId
            internal: false
          }
        }
  )
}

module currentImage 'fetch-container-image.bicep' = {
  name: 'api-current-image'
  params: {
    exists: apiExists
    name: appName
  }
}

resource app 'Microsoft.App/containerApps@2024-03-01' = {
  name: appName
  location: location
  tags: union(tags, { 'azd-service-name': 'api' })
  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: {
      '${identity.id}': {}
    }
  }
  properties: {
    managedEnvironmentId: environment.id
    workloadProfileName: 'Consumption'
    configuration: {
      activeRevisionsMode: 'Single'
      ingress: {
        external: true
        targetPort: 8000
        transport: 'auto'
        allowInsecure: false
      }
      registries: [
        {
          server: registry.properties.loginServer
          identity: identity.id
        }
      ]
    }
    template: {
      containers: [
        {
          name: 'api'
          image: apiExists ? currentImage.outputs.image : placeholderImage
          resources: {
            cpu: json(cpu)
            memory: memory
          }
          env: concat(envVars, identityVars, [
            { name: 'AZURE_CLIENT_ID', value: identity.properties.clientId }
          ])
          probes: apiExists ? [
            {
              type: 'Liveness'
              httpGet: {
                path: '/health'
                port: 8000
                scheme: 'HTTP'
              }
              initialDelaySeconds: 10
              periodSeconds: 10
            }
            {
              type: 'Readiness'
              httpGet: {
                path: '/health'
                port: 8000
                scheme: 'HTTP'
              }
              periodSeconds: 10
            }
          ] : []
        }
      ]
      scale: {
        minReplicas: minReplicas
        maxReplicas: maxReplicas
      }
    }
  }
  dependsOn: [
    acrPull
  ]
}

output name string = app.name
output uri string = 'https://${app.properties.configuration.ingress.fqdn}'
output identityPrincipalId string = identity.properties.principalId
output registryLoginServer string = registry.properties.loginServer
