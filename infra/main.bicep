targetScope = 'subscription'

@minLength(1)
@maxLength(64)
@description('Name of the azd environment; used to name the resource group and tag resources.')
param environmentName string

@minLength(1)
@description('Primary location for all resources. Default Sweden Central — reliably open to new customers and has Azure OpenAI (gpt-4o GlobalStandard) + Speech + Container Apps. Some EU regions (West/North Europe) may reject new customers.')
param location string = 'swedencentral'

@description('Azure OpenAI model deployment capacity in thousands of tokens/min.')
param openAiCapacity int = 30

@description('Azure OpenAI model name. Use gpt-4o-mini if gpt-4o has no quota — it also supports structured outputs.')
param openAiModel string = 'gpt-4o'

@description('Azure OpenAI model version (must support structured outputs). Empty = use the region default for the chosen model (robust against deprecations and model switches).')
param openAiModelVersion string = ''

@description('Azure OpenAI deployment SKU. GlobalStandard is the most widely available in EU regions; use DataZoneStandard to keep inference in the EU data zone.')
@allowed([
  'GlobalStandard'
  'DataZoneStandard'
  'Standard'
])
param openAiSku string = 'GlobalStandard'

var tags = { 'azd-env-name': environmentName }
var resourceToken = toLower(uniqueString(subscription().id, environmentName, location))

resource rg 'Microsoft.Resources/resourceGroups@2022-09-01' = {
  name: 'rg-${environmentName}'
  location: location
  tags: tags
}

module resources 'resources.bicep' = {
  name: 'resources'
  scope: rg
  params: {
    location: location
    tags: tags
    resourceToken: resourceToken
    openAiCapacity: openAiCapacity
    openAiModel: openAiModel
    openAiModelVersion: openAiModelVersion
    openAiSku: openAiSku
  }
}

output AZURE_LOCATION string = location
output AZURE_CONTAINER_REGISTRY_ENDPOINT string = resources.outputs.AZURE_CONTAINER_REGISTRY_ENDPOINT
output AZURE_OPENAI_ENDPOINT string = resources.outputs.AZURE_OPENAI_ENDPOINT
output WEB_URI string = resources.outputs.WEB_URI
