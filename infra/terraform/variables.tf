variable "project_name" {
  type    = string
  default = "govfuel"
}

variable "aws_region" {
  type    = string
  default = "us-east-1"
}

variable "vpc_cidr" {
  type    = string
  default = "10.80.0.0/16"
}
