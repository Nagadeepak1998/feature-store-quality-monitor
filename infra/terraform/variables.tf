variable "aws_region" {
  type        = string
  description = "AWS region for the deployment skeleton."
  default     = "us-west-2"
}

variable "repository_name" {
  type        = string
  description = "ECR repository name for the monitor image."
  default     = "feature-store-quality-monitor"
}

