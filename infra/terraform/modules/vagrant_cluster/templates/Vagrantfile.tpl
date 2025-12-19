Vagrant.configure("2") do |config|
  config.vm.box = "${box_name}"

  config.vm.network "public_network", bridge: (ENV['HYPERV_SWITCH'] || "Default Switch")

  config.vm.provider "hyperv" do |h|
    h.vmname = "${project_name}"
    h.memory = ${default_memory_mb}
    h.cpus   = ${default_cpus}
  end

${vm_blocks}
end
