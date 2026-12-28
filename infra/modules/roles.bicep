// Role assignments. Least privilege, no keys anywhere.
//
// The person running azd: can create the index and load documents, and call the models.
// The API's managed identity: can read the index and call the models. In the secure
// profile it can also write the index, because only the app can reach Search there.

param principalId string

@allowed([
  'User'
  'ServicePrincipal'
])
param principalType string

param appPrincipalId string
param appCanWriteIndex bool
param searchName string
param foundryName string

var roleIds = {
  searchIndexDataReader: '1407120a-92aa-4202-b7e9-c0e197c71c8f'
  searchIndexDataContributor: '8ebe5a00-799e-43f5-93ac-243d3dce84a7'
  searchServiceContributor: '7ca78c08-252a-4471-8644-bb5ff32d4ba0'
  cognitiveServicesOpenAiUser: '5e0bd9bd-7b93-4f28-af87-19fc36ad61bd'
  // Foundry User (formerly Azure AI User). Role IDs did not change with the rename.
  foundryUser: '53ca6127-db72-4b80-b1b0-d745d6d5456d'
}

var hasUser = !empty(principalId)
var hasApp = !empty(appPrincipalId)
var hasFoundry = !empty(foundryName)
var hasSearch = !empty(searchName)

var userSearchRoles = [
  roleIds.searchIndexDataContributor
  roleIds.searchServiceContributor
]
var appSearchRoles = appCanWriteIndex
  ? [
      roleIds.searchIndexDataReader
      roleIds.searchIndexDataContributor
      roleIds.searchServiceContributor
    ]
  : [
      roleIds.searchIndexDataReader
    ]
var userModelRoles = [
  roleIds.cognitiveServicesOpenAiUser
  roleIds.foundryUser
]
// The app only calls /openai/v1. Foundry User would also let it read the resource's keys.
var appModelRoles = [
  roleIds.cognitiveServicesOpenAiUser
]

resource search 'Microsoft.Search/searchServices@2023-11-01' existing = if (hasSearch) {
  name: searchName
}

resource foundry 'Microsoft.CognitiveServices/accounts@2025-06-01' existing = if (hasFoundry) {
  name: foundryName
}

resource userSearch 'Microsoft.Authorization/roleAssignments@2022-04-01' = [
  for roleId in userSearchRoles: if (hasUser && hasSearch) {
    scope: search
    name: guid(resourceGroup().id, searchName, principalId, roleId)
    properties: {
      roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', roleId)
      principalId: principalId
      principalType: principalType
    }
  }
]

resource appSearch 'Microsoft.Authorization/roleAssignments@2022-04-01' = [
  for roleId in appSearchRoles: if (hasApp && hasSearch) {
    scope: search
    name: guid(resourceGroup().id, searchName, appPrincipalId, roleId)
    properties: {
      roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', roleId)
      principalId: appPrincipalId
      principalType: 'ServicePrincipal'
    }
  }
]

resource userModels 'Microsoft.Authorization/roleAssignments@2022-04-01' = [
  for roleId in userModelRoles: if (hasUser && hasFoundry) {
    scope: foundry
    name: guid(resourceGroup().id, foundryName, principalId, roleId)
    properties: {
      roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', roleId)
      principalId: principalId
      principalType: principalType
    }
  }
]

resource appModels 'Microsoft.Authorization/roleAssignments@2022-04-01' = [
  for roleId in appModelRoles: if (hasApp && hasFoundry) {
    scope: foundry
    name: guid(resourceGroup().id, foundryName, appPrincipalId, roleId)
    properties: {
      roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', roleId)
      principalId: appPrincipalId
      principalType: 'ServicePrincipal'
    }
  }
]
