# ==============================================================================
# Terraform Configuration for AWS ECS Fargate Deployment
# This file provisions the ECR registry, ECS cluster, and Fargate task
# ==============================================================================

terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

# Configure the AWS Provider (Targeting Europe region for Valencia proximity)
provider "aws" {
  region = "eu-west-1" # Ireland (highly cost-effective and close to Spain)
}

# 1. Elastic Container Registry (ECR) to store our Docker images
resource "aws_ecr_repository" "app_repo" {
  name                 = "modern-dataops-app"
  image_tag_mutability = "MUTABLE"

  image_scanning_configuration {
    scan_on_push = true # Automatically scans images for security vulnerabilities
  }
}

# 2. Elastic Container Service (ECS) Cluster
resource "aws_ecs_cluster" "dataops_cluster" {
  name = "dataops-production-cluster"
}

# 3. IAM Role for ECS Task Execution (Allows ECS to pull images from ECR and log to CloudWatch)
resource "aws_iam_role" "ecs_execution_role" {
  name = "ecs-task-execution-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "ecs-tasks.amazonaws.com"
        }
      }
    ]
  })
}

# Attach the standard AWS policy for ECS execution to our role
resource "aws_iam_role_policy_attachment" "ecs_execution_attach" {
  role       = aws_iam_role.ecs_execution_role.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy"
}

# 4. ECS Task Definition (Configures resources and container specifications)
resource "aws_ecs_task_definition" "app_task" {
  family                   = "dataops-pipeline-task"
  network_mode             = "awsvpc" # Required for Fargate
  requires_compatibilities = ["FARGATE"]
  cpu                      = "256"   # 0.25 vCPU (Cost-efficient)
  memory                   = "512"   # 512MB RAM
  execution_role_arn       = aws_iam_role.ecs_execution_role.arn

  container_definitions = jsonencode([
    {
      name      = "dataops-app"
      image     = "${aws_ecr_repository.app_repo.repository_url}:latest"
      essential = true
      
      environment = [
        { name = "DB_HOST", value = "db-prod-placeholder" }, # Will be updated with real DB host
        { name = "DB_NAME", value = "valencia_data" }
      ]

      logConfiguration = {
        logDriver = "awslogs"
        options = {
          "awslogs-group"         = "/ecs/dataops-pipeline"
          "awslogs-region"        = "eu-west-1"
          "awslogs-stream-prefix" = "app"
        }
      }
    }
  ])
}