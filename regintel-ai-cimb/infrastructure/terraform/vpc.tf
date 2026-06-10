resource "aws_default_vpc" "default" { tags = { Name = "${var.project_name}-vpc" } }
