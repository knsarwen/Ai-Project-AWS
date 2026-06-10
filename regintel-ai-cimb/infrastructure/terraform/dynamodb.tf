resource "aws_dynamodb_table" "tables" {
  for_each = {
    cases = { hk = "case_id" rk = "created_at" }
    customers = { hk = "customer_id" rk = "entity_type" }
    transactions = { hk = "transaction_id" rk = "timestamp" }
    audit_logs = { hk = "log_id" rk = "timestamp" }
    kyc_documents = { hk = "document_id" rk = "customer_id" }
    policies = { hk = "policy_id" rk = "version" }
  }
  name = "${var.project_name}-${each.key}"
  billing_mode = "PAY_PER_REQUEST"
  hash_key = each.value.hk
  range_key = each.value.rk
  attribute { name = each.value.hk type = "S" }
  attribute { name = each.value.rk type = "S" }
  point_in_time_recovery { enabled = true }
  server_side_encryption { enabled = true }
}
