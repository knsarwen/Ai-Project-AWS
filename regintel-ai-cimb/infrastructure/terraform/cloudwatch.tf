resource "aws_cloudwatch_log_group" "app" { name = "/${var.project_name}/application" retention_in_days = 90 }
resource "aws_cloudwatch_log_group" "audit" { name = "/${var.project_name}/audit" retention_in_days = 2555 }
