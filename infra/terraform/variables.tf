variable "project_name" {
  type    = string
  default = "ty-datastreaming"
}

variable "vagrant_dir" {
  type    = string
  default = "../vagrant"
}

variable "ansible_inventory_path" {
  type    = string
  default = "../ansible/inventory/hosts.ini"
}

variable "box_name" {
  type    = string
  default = "generic/ubuntu2204" # hyperv destekli
}

variable "default_cpus" {
  type    = number
  default = 4
}

variable "default_memory_mb" {
  type    = number
  default = 1024
}

variable "hyperv_switch" {
  type    = string
  default = "Default Switch"
}

variable "ansible_dir" {
  type    = string
  default = "../ansible"
}

variable "backend_api_dir" {
  type        = string
  default = "../../backend-api"
}