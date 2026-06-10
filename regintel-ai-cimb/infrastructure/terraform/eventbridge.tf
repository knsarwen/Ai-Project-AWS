resource "aws_cloudwatch_event_bus" "main" { name = "${var.project_name}-events" }
