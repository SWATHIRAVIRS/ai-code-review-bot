from fastapi import FastAPI, Request, HTTPException
import hmac, hashlib, os
from dotenv import load_dotenv

load_dotenv()
app = FastAPI()
SECRET = os.getenv("GITHUB_WEBHOOK_SECRET")

@app.get("/")
def root():
    return {"status": "bot is running"}

@app.post("/webhook")
async def webhook(request: Request):
    body = await request.body()

    # Verify it's actually from GitHub
    sig = request.headers.get("X-Hub-Signature-256", "")
    expected = "sha256=" + hmac.new(
        SECRET.encode(), body, hashlib.sha256
    ).hexdigest()
    if not hmac.compare_digest(sig, expected):
        raise HTTPException(status_code=401, detail="Invalid signature")

    payload = await request.json()
    action = payload.get("action")
    pr = payload.get("pull_request")

    if action in ["opened", "synchronize"] and pr:
        print(f"PR #{pr['number']} — {pr['title']}")
    return {"status": "ok"}