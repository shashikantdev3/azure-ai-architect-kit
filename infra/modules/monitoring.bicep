// Log Analytics and Application Insights. A daily cap (1 GB by default) keeps a runaway log loop cheap.

param location string
param tags object
param token string

@description('Daily ingestion cap in GB. -1 means no cap.')
param dailyCapGb int = 1

resource logs 'Microsoft.OperationalInsights/workspaces@2023-09-01' = {
  name: 'log-${token}'
  location: location
  tags: tags
  properties: {
    sku: {
      name: 'PerGB2018'
    }
    retentionInDays: 30
    workspaceCapping: {
      dailyQuotaGb: dailyCapGb
    }
  }
}

resource appInsights 'Microsoft.Insights/components@2020-02-02' = {
  name: 'appi-${token}'
  location: location
  tags: tags
  kind: 'web'
  properties: {
    Application_Type: 'web'
    WorkspaceResourceId: logs.id
  }
}

output logAnalyticsName string = logs.name
output logAnalyticsId string = logs.id
output appInsightsConnectionString string = appInsights.properties.ConnectionString
