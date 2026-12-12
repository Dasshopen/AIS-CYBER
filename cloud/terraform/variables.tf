variable "aws_region" {
  description = "AWS region assigned to the Aegis Free Tier project."
  type        = string
  default     = "eu-north-1"

  validation {
    condition     = var.aws_region == "eu-north-1"
    error_message = "This deployment is intentionally limited to the eu-north-1 project region."
  }
}

variable "instance_type" {
  description = "Free Tier eligible EC2 size selected from measured local usage."
  type        = string
  default     = "t3.small"

  validation {
    condition     = var.instance_type == "t3.small"
    error_message = "The validated Aegis deployment size is t3.small."
  }
}

variable "repository_url" {
  description = "Public Aegis source repository cloned during first boot."
  type        = string
  default     = "https://github.com/Dasshopen/AIS-CYBER.git"
}

variable "repository_ref" {
  description = "Git branch deployed by the EC2 bootstrap process."
  type        = string
  default     = "main"
}
