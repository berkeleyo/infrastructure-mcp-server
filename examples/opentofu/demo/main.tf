module "infrastructure" {
  source = "./.."

  python      = var.python
  config_file = abspath("${path.module}/../../server.yaml")
}

variable "python" {
  type        = string
  description = "Python executable with the MCP server installed."
}

output "fixture_resource_count" {
  value = nonsensitive(length(module.infrastructure.inventory.resources))
}
