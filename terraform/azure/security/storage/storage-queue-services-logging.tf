resource "azurerm_storage_account" "good_example" {
    name                     = "example"
    resource_group_name      = data.azurerm_resource_group.example.name
    location                 = data.azurerm_resource_group.example.location
    account_tier             = "Standard"
    account_replication_type = "GRS"
    queue_properties  {
    logging {
        delete                = true
        read                  = true
        write                 = true
        version               = "1.0"
        retention_policy_days = 10
    }
  }
}

# ok: storage-queue-services-logging
# Storage account that does not use storage queues: no queue_properties block.
resource "azurerm_storage_account" "no_queue_properties" {
    name                              = "myazurestorageacc"
    resource_group_name               = "myazureresourcegroup"
    location                          = "australiaeast"
    account_tier                      = "Standard"
    account_replication_type          = "GRS"
    allow_nested_items_to_be_public   = false
    infrastructure_encryption_enabled = true
    min_tls_version                   = "TLS1_2"
    shared_access_key_enabled         = false

    blob_properties {
      delete_retention_policy {
        days = 31
      }
      container_delete_retention_policy {
        days = 31
      }
      versioning_enabled  = true
      change_feed_enabled = true
    }
}

# ruleid: storage-queue-services-logging
resource "azurerm_storage_account" "bad_example" {
    name                     = "example"
    resource_group_name      = data.azurerm_resource_group.example.name
    location                 = data.azurerm_resource_group.example.location
    account_tier             = "Standard"
    account_replication_type = "GRS"
    queue_properties  {
  }
}

# Uses storage queues but configures no logging for them.
# ruleid: storage-queue-services-logging
resource "azurerm_storage_account" "bad_example_no_logging" {
    name                     = "example2"
    resource_group_name      = data.azurerm_resource_group.example.name
    location                 = data.azurerm_resource_group.example.location
    account_tier             = "Standard"
    account_replication_type = "GRS"
    queue_properties  {
    hour_metrics {
        enabled               = true
        include_apis          = true
        retention_policy_days = 7
        version               = "1.0"
    }
  }
}
