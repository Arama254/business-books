import requests
import base64

KEY = "JGMBj7g6G5vkFGs3rOQhEYYSp9wAfGFyxuJyt6pjJg9F6jqD"
SECRET = "KDKiGMAtL2nAGzaKckXKiwlKs1nFNjmOAmXe90npVUOxLlpBDmkJiCgNOGVAtA4y"
SHORTCODE = "174379"
CALLBACK_URL = "https://dz916baac64b5a.lhr.life/payment/callback"

auth = base64.b64encode(f"{KEY}:{SECRET}".encode()).decode()
r = requests.get(
    "https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials",
    headers={"Authorization": f"Basic {auth}"}
)
token = r.json().get("access_token")
print(f"Token: {token[:20]}...")

response = requests.post(
    "https://sandbox.safaricom.co.ke/mpesa/c2b/v1/registerurl",
    json={
        "ShortCode": SHORTCODE,
        "ResponseType": "Completed",
        "ConfirmationURL": CALLBACK_URL,
        "ValidationURL": CALLBACK_URL
    },
    headers={"Authorization": f"Bearer {token}"}
)
print(response.json())
