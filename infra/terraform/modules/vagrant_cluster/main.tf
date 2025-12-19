locals {
  nodes = [
    { name="ansible-contoller-1", role="ansible",        rack="az-1" },
    { name="kafka-broker-1",      role="broker",        rack="az-1" },
    { name="kafka-broker-2",      role="broker",        rack="az-1" },
    { name="kafka-broker-3",      role="broker",        rack="az-2" },
    { name="kafka-broker-4",      role="broker",        rack="az-2" },
    { name="kafka-controller-1",  role="controller",    rack="az-1" },
    { name="kafka-controller-2",  role="controller",    rack="az-2" },
    { name="kafka-controller-3",  role="controller",    rack="az-3" },
    { name="kafka-connect-1",     role="connect",       rack="az-1" },
    { name="observability-1",     role="observability", rack="az-1" },
  ]

  vm_blocks = join("\n\n", [
    for n in local.nodes : <<-EOT
    config.vm.define "${n.name}" do |vm|
      vm.vm.hostname = "${n.name}"
      vm.vm.provision "shell", inline: "sudo sh -c 'echo ${n.rack} > /etc/cluster_rack && echo ${n.role} > /etc/cluster_role'"
    end
    EOT
  ])

  vagrantfile_content = templatefile("${path.module}/templates/Vagrantfile.tpl", {
    box_name          = var.box_name
    project_name      = var.project_name
    default_cpus      = var.default_cpus
    default_memory_mb = var.default_memory_mb
    vm_blocks         = local.vm_blocks
  })
}

resource "local_file" "vagrantfile" {
  filename = "${var.vagrant_dir}/Vagrantfile"
  content  = local.vagrantfile_content
}
