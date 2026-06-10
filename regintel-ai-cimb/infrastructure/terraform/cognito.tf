resource "aws_cognito_user_pool" "main" {
  name = "${var.project_name}-users"
  auto_verified_attributes = ["email"]
  mfa_configuration = "OPTIONAL"
  software_token_mfa_configuration { enabled = true }
  password_policy { minimum_length = 12 require_lowercase = true require_uppercase = true require_numbers = true require_symbols = true }
}
resource "aws_cognito_user_pool_client" "main" {
  name = "${var.project_name}-app-client"
  user_pool_id = aws_cognito_user_pool.main.id
  generate_secret = true
  explicit_auth_flows = ["ALLOW_USER_SRP_AUTH", "ALLOW_REFRESH_TOKEN_AUTH"]
}
