import requests
import base64

# Sandbox credentials — copy from your Daraja dashboard "Test Credentials"
KEY = "JGMBj7g6G5vkFGs3rOQhEYYSp9wAfGFyxuJyt6pjJg9F6jqD"
SECRET = "KDKiGMAtL2nAGzaKckXKiwlKs1nFNjmOAmXe90npVUOxLlpBDmkJiCgNOGVAtA4y"

auth = base64.b64encode(f"{KEY}:{SECRET}".encode()).decode()
r = requests.get(
    "https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials",
    headers={"Authorization": f"Basic {auth}"},
    verify=True
)
print("Status:", r.status_code)
print("Body:", repr(r.text))
