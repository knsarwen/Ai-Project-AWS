variable "aws_region" { description = "AWS region" type = string default = "ap-southeast-1" }
variable "environment" { description = "Environment" type = string default = "production" }
variable "project_name" { description = "Project" type = string default = "regintel-ai" }
variable "bedrock_model_id" { description = "Model" type = string default = "anthropic.claude-3-5-sonnet-20241022-v2:0" }
