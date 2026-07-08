from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from db import get_analysis, get_history, init_db, save_analysis
from main import analyze_fit, generate_cover_letter, parse_pdf

MAX_FILE_SIZE = 5 * 1024 * 1024

app = FastAPI()


@app.on_event("startup")
async def startup():
    await init_db()


class CoverLetterRequest(BaseModel):
    job_description: str
    resume_text: str
    match_analysis: dict


@app.post("/analyze")
async def analyze(
    job_description: str = Form(...),
    resume: UploadFile = File(...),
):
    if not resume.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted")

    pdf_bytes = await resume.read()

    if len(pdf_bytes) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File too large")

    resume_text = parse_pdf(pdf_bytes)

    if resume_text.startswith("Warning:"):
        raise HTTPException(
            status_code=400,
            detail="Could not extract enough text from the PDF (it may be image-based or empty)",
        )

    try:
        result = analyze_fit(job_description, resume_text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {e}") from e

    result["resume_text"] = resume_text
    await save_analysis(job_description, result)
    return result


@app.post("/cover-letter")
async def cover_letter(request: CoverLetterRequest):
    try:
        letter = generate_cover_letter(
            request.job_description, request.resume_text, request.match_analysis
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Cover letter generation failed: {e}") from e

    return {"cover_letter": letter}


@app.get("/history")
async def history():
    return await get_history()


@app.get("/history/{analysis_id}")
async def history_detail(analysis_id: int):
    result = await get_analysis(analysis_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return result


app.mount("/", StaticFiles(directory="static", html=True), name="static")
