output "instance_id" {
  description = "EC2 instance identifier used by Systems Manager."
  value       = aws_instance.aegis.id
}

output "instance_private_ip" {
  description = "Private address of the Aegis EC2 instance."
  value       = aws_instance.aegis.private_ip
}

output "ssm_shell_command" {
  description = "Open an administrative shell without exposing SSH."
  value       = "aws ssm start-session --target ${aws_instance.aegis.id} --region ${var.aws_region} --profile aegis"
}

output "portal_tunnel_command" {
  description = "Forward the local portal port through Systems Manager."
  value       = "aws ssm start-session --target ${aws_instance.aegis.id} --document-name AWS-StartPortForwardingSession --parameters '{\"portNumber\":[\"8080\"],\"localPortNumber\":[\"8080\"]}' --region ${var.aws_region} --profile aegis"
}

output "grafana_tunnel_command" {
  description = "Forward the local Grafana port through Systems Manager."
  value       = "aws ssm start-session --target ${aws_instance.aegis.id} --document-name AWS-StartPortForwardingSession --parameters '{\"portNumber\":[\"3000\"],\"localPortNumber\":[\"3000\"]}' --region ${var.aws_region} --profile aegis"
}
