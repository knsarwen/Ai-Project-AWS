resource "aws_s3_bucket" "buckets" {
  for_each = toset(["documents","evidence","reports","knowledge-base"])
  bucket = "${var.project_name}-${each.value}-${data.aws_caller_identity.current.account_id}"
}
resource "aws_s3_bucket_versioning" "versioning" {
  for_each = aws_s3_bucket.buckets
  bucket = each.value.id
  versioning_configuration { status = "Enabled" }
}
resource "aws_s3_bucket_public_access_block" "public" {
  for_each = aws_s3_bucket.buckets
  bucket = each.value.id
  block_public_acls = true
  block_public_policy = true
  ignore_public_acls = true
  restrict_public_buckets = true
}
