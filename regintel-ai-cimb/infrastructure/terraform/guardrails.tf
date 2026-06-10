resource "aws_bedrock_guardrail_version" "v1" {
  guardrail_id = aws_bedrock_guardrail.compliance.id
  description = "Initial version"
}
