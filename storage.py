from google.cloud import firestore

# Automatically uses Cloud Run's attached service account via Application Default Credentials
db = firestore.Client(project="finance-tracker-api-2026")
DOC_REF = db.collection("finance_tracker").document("state")


def load_transactions(file_path=None):
    doc = DOC_REF.get()
    if not doc.exists:
        return []
    data = doc.to_dict() or {}
    return data.get("transactions", [])


def save_transactions(transactions, file_path=None):
    DOC_REF.set({"transactions": transactions})