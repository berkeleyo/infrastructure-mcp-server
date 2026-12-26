terraform {
  required_providers {
    external = {
      source  = "hashicorp/external"
      version = "~> 2.3"
    }
  }
}

variable "python" {
  description = "Python executable with infrastructure-mcp-server installed."
  type        = string
}

variable "config_file" {
  description = "Absolute path to the MCP server configuration."
  type        = string
}

variable "profile" {
  description = "Authorized infrastructure discovery profile."
  type        = string
  default     = "portfolio_offline"
}

data "external" "inventory" {
  program = [var.python, "${path.module}/inventory.py"]
  query = {
    config_file = var.config_file
    profile     = var.profile
  }
}

output "inventory" {
  description = "Inventory returned by the existing MCP server."
  value       = jsondecode(data.external.inventory.result.inventory)
  sensitive   = true
}
