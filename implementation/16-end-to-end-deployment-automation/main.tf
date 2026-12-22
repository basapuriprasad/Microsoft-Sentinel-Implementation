terraform {
  required_version = ">= 1.10.0, < 2.0.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "4.39.0"
    }
  }
  backend "azurerm" {
    use_azuread_auth = true
  }
}

provider "azurerm" {
  features {
    resource_group {
      prevent_deletion_if_contains_resources = true
    }
  }
  subscription_id                 = var.subscription_id
  tenant_id                       = var.tenant_id
  resource_provider_registrations = "none"
}

locals {
  prefix = "${var.name_prefix}-${var.environment}"
  tags   = { Environment = var.environment, ManagedBy = "Terraform" }
}

module "foundation" {
  source         = "../11-terraform-sentinel-deployment/modules/foundation"
  prefix         = local.prefix
  location       = var.location
  retention_days = var.retention_days
  tags           = local.tags
}

module "collection" {
  count               = var.linux_collection ? 1 : 0
  source              = "../11-terraform-sentinel-deployment/modules/collection"
  prefix              = local.prefix
  location            = var.location
  resource_group_name = module.foundation.resource_group_name
  workspace_id        = module.foundation.workspace_id
  linux_machine_ids   = var.linux_machine_ids
  tags                = local.tags
}

module "diagnostics" {
  source                 = "../11-terraform-sentinel-deployment/modules/diagnostics"
  prefix                 = local.prefix
  subscription_id        = var.subscription_id
  workspace_id           = module.foundation.workspace_id
  enable_activity_export = var.activity_export
}

module "access" {
  source           = "../11-terraform-sentinel-deployment/modules/access"
  scope            = module.foundation.resource_group_id
  reader_group_ids = var.reader_group_ids
}

module "analytics" {
  count                  = var.analytics_create ? 1 : 0
  source                 = "../11-terraform-sentinel-deployment/modules/analytics"
  workspace_id           = module.foundation.workspace_id
  enable_analytics_rules = var.analytics_enable
  depends_on             = [module.diagnostics]
}

output "workspace_id" {
  value = module.foundation.workspace_id
}
output "linux_dcr_id" {
  value = try(module.collection[0].dcr_id, null)
}
