output "nodes" {
  value = local.nodes
}

output "vagrantfile_sha" {
  value = sha256(local.vagrantfile_content)
}
