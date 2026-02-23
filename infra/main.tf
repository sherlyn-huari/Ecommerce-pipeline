terraform {
    required_providers {
        azurerm = {
            source = "hashicorp/azurerm"
            version = "~> 3.0"
        }
    }
}

provider "azurerm" {
    features {}
}

resource "azurerm_resource_group" "rg" {
    name     = var.resource_group_name
    location = var.location
}

resource "azurerm_storage_account" "datalake" {
    name                     = var.storage_account_name
    resource_group_name      = azurerm_resource_group.rg.name
    location                 = azurerm_resource_group.rg.location
    account_tier             = "Standard"
    account_replication_type = "LRS"
    is_hns_enabled           = true
}

resource "azurerm_storage_container" "raw" {
    name                     = "raw"
    storage_account_name     = azurerm_storage_account.datalake.name
    container_access_type    = "private"
}

resource "azurerm_storage_container" "bronze" {
    name                     = "bronze"
    storage_account_name     = azurerm_storage_account.datalake.name
    container_access_type    = "private"
}

resource "azurerm_storage_container" "silver" {
    name                     = "silver"
    storage_account_name     = azurerm_storage_account.datalake.name
    container_access_type    = "private"
}

resource "azurerm_storage_container" "gold" {
    name                     = "gold"
    storage_account_name     = azurerm_storage_account.datalake.name
    container_access_type    = "private"
}

resource "azurerm_databricks_workspace" "databricks" {
    name                    = var.databricks_workspace_name
    resource_group_name     = azurerm_resource_group.rg.name
    location                = azurerm_resource_group.rg.location
    sku                     = "premium"
}
