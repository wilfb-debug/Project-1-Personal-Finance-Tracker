# 1. Dedicated Least-Privilege Service Account for Cloud Run
resource "google_service_account" "finance_tracker_sa" {
  account_id   = "finance-tracker-sa"
  display_name = "Finance Tracker Cloud Run Runtime SA"
}

# 2. IAM Bindings: Firestore access + Secret Manager accessor
resource "google_project_iam_member" "firestore_user" {
  project = var.project_id
  role    = "roles/datastore.user"
  member  = "serviceAccount:${google_service_account.finance_tracker_sa.email}"
}

resource "google_project_iam_member" "secret_accessor" {
  project = var.project_id
  role    = "roles/secretmanager.secretAccessor"
  member  = "serviceAccount:${google_service_account.finance_tracker_sa.email}"
}

# 3. Secret Manager container for the API Key
resource "google_secret_manager_secret" "finance_api_key" {
  secret_id = "finance-api-key"

  replication {
    auto {}
  }
}

# 4. Artifact Registry Docker Repository
resource "google_artifact_registry_repository" "docker_repo" {
  location      = var.region
  repository_id = "cloud-run-source-deploy"
  format        = "DOCKER"
  description   = "Container images for Finance Tracker API"
}

# 5. Cloud Run v2 Service with FinOps scaling caps & Secret injection
resource "google_cloud_run_v2_service" "api" {
  name     = var.service_name
  location = var.region
  ingress  = "INGRESS_TRAFFIC_ALL"

  template {
    service_account = google_service_account.finance_tracker_sa.email

    scaling {
      min_instance_count = 0
      max_instance_count = 3
    }

    containers {
      image = var.image_tag

      ports {
        container_port = 8000
      }

      env {
        name = "FINANCE_API_KEY"
        value_source {
          secret_key_ref {
            secret  = google_secret_manager_secret.finance_api_key.secret_id
            version = "latest"
          }
        }
      }
    }
  }

  lifecycle {
    ignore_changes = [
      template[0].containers[0].image,
      client,
      client_version,
      scaling,
    ]
  }
}

# 6. Allow public HTTPS traffic (FastAPI enforces X-API-Key authentication)
resource "google_cloud_run_v2_service_iam_member" "public_invoker" {
  name     = google_cloud_run_v2_service.api.name
  location = google_cloud_run_v2_service.api.location
  role     = "roles/run.invoker"
  member   = "allUsers"
}
