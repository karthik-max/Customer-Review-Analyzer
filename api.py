from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from google import genai
from dotenv import load_dotenv
from google.genai import types
from google.genai.errors import ServerError

from database import init_db, insert_feedback, list_feedback

load_dotenv()
client = genai.Client()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(lifespan=lifespan)

#skeleton for the review model
class Review(BaseModel):
    text:str
#skeleton for the analysis model
class Analysis(BaseModel):
    label:str
    score:int
    theme:str


class SaveFeedback(BaseModel):
    review: str
    label: str
    score: int
    theme: str


@app.post('/analyze', response_model=Analysis)
def analyze_review(review: Review):
    prompt = f"""Analyze this customer review.
label must be one of the following: positive, negative, neutral
score must be an integer between 1 and 5 with 1 being very bad and 5 being very good
theme must be one lowercase word for the main topic of the review
Review: {review.text}"""
    try:
        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=Analysis,
                thinking_config=types.ThinkingConfig(thinking_level="low"),
            ),
        )
    except ServerError as exc:
        if exc.code == 503:
            raise HTTPException(
                status_code=503,
                detail=(
                    "Gemini is temporarily overloaded (503). "
                    "Wait a minute and try again, or switch to a less busy model."
                ),
            ) from exc
        raise HTTPException(status_code=502, detail="Gemini API error.") from exc
    return response.parsed


@app.post("/feedback")
def save_feedback(payload: SaveFeedback):
    feedback_id = insert_feedback(
        payload.review,
        payload.label,
        payload.score,
        payload.theme,
    )
    return {"id": feedback_id, **payload.model_dump()}


@app.get("/feedback")
def get_feedback():
    return list_feedback()
