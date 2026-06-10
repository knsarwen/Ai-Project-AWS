resource "aws_bedrock_guardrail" "compliance" {
  name = "${var.project_name}-guardrails"
  blocked_input_messaging = "Request blocked by compliance policy."
  blocked_outputs_messaging = "Response blocked by compliance guardrails."
  content_policy_config {
    filters_config { type = "SEXUAL" input_strength = "HIGH" output_strength = "HIGH" }
    filters_config { type = "HATE" input_strength = "HIGH" output_strength = "HIGH" }
    filters_config { type = "MISCONDUCT" input_strength = "HIGH" output_strength = "HIGH" }
  }
}
