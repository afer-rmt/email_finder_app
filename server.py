import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from starlette.responses import RedirectResponse, FileResponse

from chat import ChatResponse, ChatRequest

app = FastAPI(
    title = "Email Finder CHAT",
    version = "0.1"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # fine for local dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

N8N_URL_WEBHOOK = "https://dev-skillbourg-n8n-318547079714.europe-west1.run.app/webhook/find-email"

@app.get("/")
async def index():
    return FileResponse("./chat.html")
@app.post("/chat", response_model = ChatResponse)
async def chat(chat: ChatRequest):
    async with httpx.AsyncClient(timeout=120) as client:
        try:
            response = await client.post(
                N8N_URL_WEBHOOK,
                json = {"message": chat.message}
            )
        except httpx.RequestError as e:
            raise HTTPException(status_code=502, detail=f"n8n service unavailable {e}")

    if response.status_code != 200:
        raise HTTPException(status_code=500, detail="n8n workflow failed")

    try:
        data = response.json()
        print(data)
        message = data.get("message", "Please try again.")
        print(message)
    except (KeyError, IndexError, ValueError) as e:
        raise HTTPException(status_code=500, detail=f"n8n workflow failed {e}")

    return ChatResponse(message=message)





