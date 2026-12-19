variable "region"      { default = "ap-south-1" }
variable "key_name"    { description = "Existing EC2 key pair name" }
variable "my_ip_cidr"  { description = "Your public IP, e.g. 203.0.113.5/32" }
variable "repo_url"    { description = "Git URL of this project" }
variable "alert_email" { description = "Email for CloudWatch alarms" }
