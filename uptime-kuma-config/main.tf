# Uptime Kuma's configuration, applied by labctl's OpenTofu connector (tofu.apply).
# labctl writes the provider's endpoint itself; the password comes from labctl's secret
# store as a sensitive variable and is never written here.

terraform {
  required_providers {
    uptimekuma = {
      source  = "registry.opentofu.org/breml/uptimekuma"
      version = "= 0.7.0"
    }
  }
}

variable "admin_user" {
  type        = string
  description = "The Uptime Kuma account labctl signs in as"
  default     = "admin"
}

variable "admin_password" {
  type      = string
  sensitive = true
}

provider "uptimekuma" {
  username = var.admin_user
  password = var.admin_password
}

# The demo app through Cloudflare Access: an answer without a sign-in is Access's
# redirect, so 302 means the tunnel, the hostname and Access all work.
resource "uptimekuma_monitor_http" "demo" {
  name                  = "demo-repo through Access"
  url                   = "https://demo.gauffin-oscarsson.com/"
  interval              = 60
  timeout               = 30
  max_redirects         = 0
  accepted_status_codes = ["302"]
  active                = true
}
