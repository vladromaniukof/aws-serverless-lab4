variable "topic_name" { type = string }
variable "email_address" { type = string }

resource "aws_sns_topic" "alerts" {
  name = var.topic_name
}

resource "aws_sns_topic_subscription" "email_sub" {
  topic_arn = aws_sns_topic.alerts.arn
  protocol  = "email"
  endpoint  = var.email_address
}

output "topic_arn" {
  value = aws_sns_topic.alerts.arn
}
