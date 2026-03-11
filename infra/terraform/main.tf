terraform {
  required_version = ">= 1.7.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

module "network" {
  source = "./modules/network"
  name   = var.project_name
  cidr   = var.vpc_cidr
}

# Base mínima preparada para staging/producción.
# TODO: añadir módulos RDS, Redis, Kafka, ALB y storage por proveedor.
