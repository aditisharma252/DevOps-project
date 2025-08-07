output "alb_dns_name" {
  description = "Public DNS name of the load balancer (frontend entry)"
  value       = aws_lb.alb.dns_name
}

output "frontend_ecr_uri" {
  description = "ECR URI for frontend image"
  value       = aws_ecr_repository.frontend.repository_url
}

output "backend_ecr_uri" {
  description = "ECR URI for backend image"
  value       = aws_ecr_repository.backend.repository_url
}

output "ecs_cluster_arn" {
  description = "ECS cluster ARN"
  value       = aws_ecs_cluster.this.arn
}
