output "cloud_run_url" {
  description = "Live HTTPS URL of the Finance Tracker API"
  value       = google_cloud_run_v2_service.api.uri
}

output "service_account_email" {
  description = "Dedicated runtime service account email"
  value       = google_service_account.finance_tracker_sa.email
}
