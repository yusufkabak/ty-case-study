output "nodes" {
  value = module.cluster.nodes
}

output "ansible_inventory" {
  value = var.ansible_inventory_path
}
