from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright
import os

app = FastAPI()

load_dotenv()
token = os.getenv("SECURE_TOKEN")

security = HTTPBearer()

class PictureRequest(BaseModel):
    username: str

def authorize(credentials: HTTPAuthorizationCredentials = Depends(security)):
    given_token = credentials.credentials

    if not given_token:
        raise HTTPException(
            status_code=401,
            detail="No SECURE_TOKEN given!"
        )

    if given_token != token:
        raise HTTPException(
            status_code=401,
            detail="Invalid SECURE_TOKEN!"
        )


@app.post("/")
def get_picture(body: PictureRequest, _: None = Depends(authorize)):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        try:
            page = browser.new_page()

            page.goto(
                f"https://www.instagram.com/{body.username}/",
                wait_until="domcontentloaded",
                timeout=30000
            )

            page.wait_for_timeout(3000)

            img = page.locator('img[alt*="profile picture" i]').first

            if not img.count():
                raise HTTPException(
                    status_code=404,
                    detail="No profile picture found!"
                )

            image_url = img.get_attribute("src")

            return {"url": image_url}

        finally:
            browser.close()