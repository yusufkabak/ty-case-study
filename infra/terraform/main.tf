module "cluster" {
  source = "./modules/vagrant_cluster"

  project_name      = var.project_name
  vagrant_dir       = var.vagrant_dir
  box_name          = var.box_name
  default_cpus      = var.default_cpus
  default_memory_mb = var.default_memory_mb
}

# 1. Generate an SSH key pair for the Ansible Controller to use
resource "tls_private_key" "ansible_key" {
  algorithm = "RSA"
  rsa_bits  = 4096
}

# 2. Save the private key to a temporary file on the host machine
resource "local_file" "ansible_private_key" {
  content         = tls_private_key.ansible_key.private_key_pem
  filename        = "${path.root}/.generated/ansible_key.pem"
  file_permission = "0600"
}

# Create a bundle to copy infra/ansible to the controller node
data "archive_file" "ansible_bundle" {
  type        = "tar.gz"
  source_dir  = var.ansible_dir
  output_path = "${path.root}/.generated/ansible_bundle.tgz"
}

# Create a bundle to copy backend-api to the controller node
data "archive_file" "backend_api_bundle" {
  type        = "tar.gz"
  source_dir  = var.backend_api_dir
  output_path = "${path.root}/.generated/backend_api_bundle.tgz"
}

# Vagrant up
resource "null_resource" "vagrant_up" {
  triggers = {
    vagrantfile_sha = module.cluster.vagrantfile_sha
  }

  provisioner "local-exec" {
    working_dir = var.vagrant_dir
    command     = "vagrant up --provider=hyperv"
  }
}

# Install Ansible on the controller and copy the ansible folder
resource "null_resource" "bootstrap_ansible_control" {
  depends_on = [null_resource.vagrant_up]

  triggers = {
    bundle_sha         = filesha1(data.archive_file.ansible_bundle.output_path)
    backend_bundle_sha = filesha1(data.archive_file.backend_api_bundle.output_path)
  }

  provisioner "local-exec" {
    working_dir = var.vagrant_dir
    interpreter = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command"]

    command = <<-PS1
      $ErrorActionPreference = "Stop"
      $vm = "ansible-contoller-1"

      $bundle = "${abspath(data.archive_file.ansible_bundle.output_path)}"

      Write-Host "==> [1/6] Install prerequisites (python venv, pip)"
      #vagrant ssh $vm -c "bash -lc 'sudo apt-get update -y && sudo apt-get install -y python3-venv python3-pip'"
      #vagrant ssh $vm -c "bash -lc 'sudo apt-get update -y && sudo DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get install -y python3-venv python3-pip'"
      vagrant ssh $vm -c "bash -lc 'set -e; sudo apt-get update -y; sudo DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get install -y python3 python3-venv python3-pip'"


      Write-Host "==> [2/6] Install Ansible (core>=2.16) in venv"
      #vagrant ssh $vm -c "bash -lc 'python3 -m venv ~/venvs/ansible216 && source ~/venvs/ansible216/bin/activate && pip install -U pip && pip install \"ansible>=9.0.0\" && ansible --version'"
      vagrant ssh $vm -c "bash -lc 'set -e; rm -rf ~/venvs/ansible216; python3 -m venv ~/venvs/ansible216; source ~/venvs/ansible216/bin/activate; python -m pip install -U pip; pip install ansible==9.*; ansible --version; which ansible; which ansible-galaxy'"


      Write-Host "==> [3/6] Uploading ansible bundle: $bundle"
      vagrant upload $bundle /home/vagrant/ansible_bundle.tgz $vm

      Write-Host "==> [4/6] Extracting bundle to ~/ansible"
      vagrant ssh $vm -c "bash -lc 'rm -rf ~/ansible && mkdir -p ~/ansible && tar -xzf ~/ansible_bundle.tgz -C ~/ansible'"

      Write-Host "==> [5/6] Verifying"
      vagrant ssh $vm -c "bash -lc 'which ansible || true; ansible --version; ls -la ~/ansible'"

      Write-Host "==> [6/6] Installing requirements"
      #vagrant ssh $vm -c "bash -lc 'cd ~/ansible && ansible-galaxy collection install -r collections/requirements.yml --force'"
      #vagrant ssh $vm -c "bash -lc 'source ~/venvs/ansible216/bin/activate && cd ~/ansible && ansible-galaxy collection install -r collections/requirements.yml --force'"
      vagrant ssh $vm -c "bash -lc 'set -e; source ~/venvs/ansible216/bin/activate; cd ~/ansible; ansible-galaxy collection install -r collections/requirements.yml --force'"

      $backend_bundle = "${abspath(data.archive_file.backend_api_bundle.output_path)}"
      Write-Host "==> [1/2] Uploading backend-api bundle: $backend_bundle"
      vagrant upload $backend_bundle /home/vagrant/backend_api_bundle.tgz $vm

      Write-Host "==> [2/2] Extracting backend-api to ~/backend-api"
      vagrant ssh $vm -c "bash -lc 'rm -rf ~/backend-api && mkdir -p ~/backend-api && tar -xzf ~/backend_api_bundle.tgz -C ~/backend-api'"
    PS1
  }
}

locals {
  controller_vm_name = "ansible-contoller-1"
}

# Copy the private key to the Controller VM's .ssh directory
resource "null_resource" "copy_private_key_to_controller" {
  depends_on = [null_resource.bootstrap_ansible_control, local_file.ansible_private_key]

  provisioner "local-exec" {
    working_dir = var.vagrant_dir
    interpreter = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command"]

    command = <<-PS1
      $ErrorActionPreference = "Stop"
      $vm = "${local.controller_vm_name}"
      
      $private_key_path = "${abspath(local_file.ansible_private_key.filename)}"

      if (-not (Test-Path $private_key_path)) { Throw "Anahtar bulunamadı: $private_key_path" }

      Write-Host "==> [Controller Setup] Creating SSH Directory: $vm"
      vagrant ssh $vm -c "mkdir -p ~/.ssh && chmod 700 ~/.ssh"

      Write-Host "==> [Controller Setup] Uploading Private Key: $vm"
      vagrant upload $private_key_path /home/vagrant/.ssh/id_rsa $vm

      Write-Host "==> [Controller Setup] Setting Key Permissions: $vm"
      vagrant ssh $vm -c "chmod 600 ~/.ssh/id_rsa"
    PS1
  }
}

# Copy the public key to all nodes
resource "null_resource" "distribute_public_key" {
  depends_on = [null_resource.copy_private_key_to_controller]

  for_each = { for node in module.cluster.nodes : node.name => node }

  provisioner "local-exec" {
    working_dir = var.vagrant_dir
    interpreter = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command"]

    command = <<-PS1
      $ErrorActionPreference = "Stop"
      $vm = "${each.value.name}"
      $public_key = "${trimspace(tls_private_key.ansible_key.public_key_openssh)}"

      Write-Host "==> [SSH Key] Distributing Public Key: $vm"
      vagrant ssh $vm -c "mkdir -p ~/.ssh && echo '$public_key' >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"
    PS1
  }
}

# --- INVENTORY ---

# 1. Run the Python script to generate 'hosts.ini' (internal mode)
resource "null_resource" "generate_internal_inventory" {
  depends_on = [
    null_resource.vagrant_up,
    null_resource.distribute_public_key
  ]
  
  triggers = {
    # Re-generate inventory if the node list changes
    node_list = join(",", [for node in module.cluster.nodes : node.name])
  }

  provisioner "local-exec" {
    working_dir = path.root
    command     = "python ../scripts/gen_inventory.py --vagrant-dir ${var.vagrant_dir} --out ${path.root}/.generated/hosts.ini --internal"
  }
}

# 2. Upload the generated hosts.ini to the Controller VM
resource "null_resource" "upload_inventory_to_controller" {
  depends_on = [
    null_resource.generate_internal_inventory,
    null_resource.bootstrap_ansible_control,
    null_resource.copy_private_key_to_controller,
    null_resource.distribute_public_key
  ]

  triggers = {
    # Use ID instead of filesha1 to avoid errors
    inventory_gen_id = null_resource.generate_internal_inventory.id
  }

  provisioner "local-exec" {
    working_dir = var.vagrant_dir
    interpreter = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command"]

    command = <<-PS1
      $ErrorActionPreference = "Stop"
      $vm = "${local.controller_vm_name}"
      
      $inventory_src = "${abspath("${path.root}/.generated/hosts.ini")}"
      
      Write-Host "==> [Inventory] Hosts dosyası yükleniyor: $vm"
      
      vagrant ssh $vm -c "mkdir -p /home/vagrant/ansible/inventory"
      
      vagrant upload $inventory_src /home/vagrant/ansible/inventory/hosts.ini $vm
    PS1
  }
}

# --- FINAL STEP: Run site.yml on the controller ---
resource "null_resource" "run_site_yml_on_controller" {
  depends_on = [
    null_resource.upload_inventory_to_controller,
    null_resource.bootstrap_ansible_control,
    null_resource.copy_private_key_to_controller,
    null_resource.distribute_public_key
  ]

  triggers = {
    site_yml_sha         = filesha1("${var.ansible_dir}/playbooks/site.yml")
    inventory_gen_id     = null_resource.generate_internal_inventory.id
    inventory_upload_id  = null_resource.upload_inventory_to_controller.id
    #inv_sha      = filesha1("${path.root}/.generated/hosts.ini")

  }

  provisioner "local-exec" {
    working_dir = var.vagrant_dir
    interpreter = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command"]

    command = <<-PS1
      $ErrorActionPreference = "Stop"
      $vm = "${local.controller_vm_name}"

      Write-Host "==> [FINAL] Running Ansible site.yml on controller: $vm"

      vagrant ssh $vm -c "bash -lc 'set -e; source ~/venvs/ansible216/bin/activate; cd ~/ansible; ansible --version; ansible-inventory -i inventory/hosts.ini --list >/dev/null; ansible-playbook -i inventory/hosts.ini playbooks/site.yml'"

    PS1
  }
}
