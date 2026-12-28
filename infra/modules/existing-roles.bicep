// Role assignments on EXISTING resources you brought (bring-your-own Foundry or AI Search).
// Deployed into the resource group of that resource. You need permission to assign roles
// there (Owner, User Access Administrator or Role Based Access Control Administrator).
// If you do not have it, leave the resource ID empty and ask the resource owner instead.

param aiName string = ''
param searchName string = ''
param principalId string

@allowed([
  'User'
  'ServicePrincipal'
])
param principalType string

param appPrincipalId string
param appCanWriteIndex bool

var roleIds = {
  searchIndexDataReader: '1407120a-92aa-4202-b7e9-c0e197c71c8f'
  searchIndexDataContributor: '8ebe5a00-799e-43f5-93ac-243d3dce84a7'
  searchServiceContributor: '7ca78c08-252a-4471-8644-bb5ff32d4ba0'
  cognitiveServicesOpenAiUser: '5e0bd9bd-7b93-4f28-af87-19fc36ad61bd'
  foundryUser: '53ca6127-db72-4b80-b1b0-d745d6d5456d'
}

var hasAi = !empty(aiName)
var hasSearch = !empty(searchName)
var userModelRoles = [
  roleIds.cognitiveServicesOpenAiUser
  roleIds.foundryUser
]
// The app only calls /openai/v1. Foundry User would also let it read the resource's keys.
var appModelRoles = [
  roleIds.cognitiveServicesOpenAiUser
]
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

var userAssignments = [
  for roleId in (hasAi ? userModelRoles : userSearchRoles): {
    principalId: principalId
    principalType: principalType
    roleId: roleId
  }
]
var appAssignments = [
  for roleId in (hasAi ? appModelRoles : appSearchRoles): {
    principalId: appPrincipalId
    principalType: 'ServicePrincipal'
    roleId: roleId
  }
]
var assignments = filter(concat(userAssignments, appAssignments), a => !empty(a.principalId))

resource ai 'Microsoft.CognitiveServices/accounts@2025-06-01' existing = if (hasAi) {
  name: aiName
}

resource search 'Microsoft.Search/searchServices@2023-11-01' existing = if (hasSearch) {
  name: searchName
}

resource aiRoles 'Microsoft.Authorization/roleAssignments@2022-04-01' = [
  for a in assignments: if (hasAi) {
    scope: ai
    name: guid(resourceGroup().id, aiName, a.principalId, a.roleId)
    properties: {
      roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', a.roleId)
      principalId: a.principalId
      principalType: a.principalType
    }
  }
]

resource searchRoles 'Microsoft.Authorization/roleAssignments@2022-04-01' = [
  for a in assignments: if (hasSearch) {
    scope: search
    name: guid(resourceGroup().id, searchName, a.principalId, a.roleId)
    properties: {
      roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', a.roleId)
      principalId: a.principalId
      principalType: a.principalType
    }
  }
]
