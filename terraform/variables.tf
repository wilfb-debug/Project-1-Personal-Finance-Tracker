variable "project_id" {
  description = "GCP Project ID"
  type        = string
  default     = "finance-tracker-api-2026"
}

variable "region" {
  description = "GCP deployment region"
  type        = string
  default     = "europe-west2"
}

variable "service_name" {
  description = "Cloud Run service name"
  type        = string
  default     = "finance-tracker-api"
}

variable "image_tag" {
  description = "Container image URI in Artifact Registry"
  type        = string
  default     = "europe-west2-docker.pkg.dev/finance-tracker-api-2026/cloud-run-source-deploy/finance-tracker-api:latest"
}
