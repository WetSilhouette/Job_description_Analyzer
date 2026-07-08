from ollama import chat, ChatResponse
import pymupdf
import json

MODEL = "gemma4"

RESPONSE_SCHEMA_EXAMPLE = {
    "match_score": 62,
    "matched_skills": ["Python"],
    "missing_skills": ["FastAPI", "PostgreSQL", "Docker"],
    "strengths": ["Strong Python background", "Database experience (MySQL is transferable)"],
    "gaps": ["No Docker experience mentioned", "Flask not FastAPI"],
    "application_tips": [
        "Highlight that Flask and FastAPI are both ASGI-based",
        "Consider doing a small Docker project before applying",
        "Mention your MySQL experience and willingness to learn PostgreSQL",
    ],
    "summary": "Solid Python foundation but missing key DevOps skills. With targeted upskilling this is a reachable role.",
}


def parse_pdf(file_bytes) -> str:
    with pymupdf.open(stream=file_bytes, filetype="pdf") as doc:
        text = chr(12).join([page.get_text() + "\n" for page in doc.pages()])
    if len(text) <= 50:
        return "Warning: very little text found - PDF may be image-based"
    else:
        return text


def analyze_fit(job_description: str, resume_text: str) -> dict:
    """Compare a job description against a resume and return a structured fit analysis."""
    prompt = f"""You are an experienced recruiter and resume analyst.
You will be given a job description and a candidate's resume. Compare them carefully and assess how well the candidate fits the role.

Respond with a JSON object that has EXACTLY this structure and these keys (the values below are just an example, not the answer):
{json.dumps(RESPONSE_SCHEMA_EXAMPLE, indent=2)}

Rules:
- "match_score" must be an integer from 0 to 100 reflecting how well the resume matches the job description.
- "matched_skills", "missing_skills", "strengths", "gaps" and "application_tips" must be arrays of short strings.
- "summary" must be a short string (1-3 sentences).
- Base the score and content strictly on the job description and resume provided below. If the resume barely relates to the job, the score must be low. If it is a near-perfect match, the score must be high.

Job description:
{job_description}

Candidate resume:
{resume_text}

Return ONLY the JSON object. No markdown code fences. No explanation before or after."""

    response: ChatResponse = chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
    )
    raw = response["message"]["content"]
    cleaned = raw.replace("```json", "").replace("```", "").strip()

    try:
        result = json.loads(cleaned)
    except json.JSONDecodeError as e:
        raise ValueError(
            f"Model did not return valid JSON. Raw response was:\n{raw}"
        ) from e

    if not isinstance(result, dict):
        raise ValueError(f"Expected a JSON object, got {type(result).__name__}: {result!r}")

    match_score = result.get("match_score")
    if not isinstance(match_score, int) or isinstance(match_score, bool) or not (0 <= match_score <= 100):
        raise ValueError(f"'match_score' must be an integer between 0 and 100, got: {match_score!r}")

    return result


def generate_cover_letter(job_description: str, resume_text: str, match_analysis: dict) -> str:
    """Write a tailored cover letter using the resume, job description and a prior fit analysis."""
    prompt = f"""You are an expert career coach writing a cover letter on behalf of a job candidate.

Use the job description, the candidate's resume, and the fit analysis below to write a tailored cover letter.

Rules:
- Write EXACTLY 3 paragraphs, under 400 words total.
- Reference specific technologies, tools and achievements that actually appear in the resume.
- Do not use generic filler phrases like "I am a hard worker" or "I am a team player".
- Address any gaps from the fit analysis honestly but positively, emphasizing transferable skills.
- Return ONLY the cover letter text. No markdown, no headers, no explanation before or after, no code fences.

Job description:
{job_description}

Candidate resume:
{resume_text}

Fit analysis:
{json.dumps(match_analysis, indent=2)}"""

    response: ChatResponse = chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
    )
    return response["message"]["content"].replace("```", "").strip()


if __name__ == "__main__":
    with open("Ivan_Derevianko_CV2.pdf", "rb") as file:
        raw_file = file.read()

    cv_text = parse_pdf(raw_file)
    job_description = """Twój zakres obowiązków

    Coding, processing and analyzing vendor invoices,
    Processing invoices in a timely manner,
    Maintain payable ageing,
    Answer accounts payable inquiries and audit queries,
    Monitor accounts to ensure payments are up to date
    Respond to ADM business inquiries - everyday contact with other ADM locations in European countries,
    Implementing improvements within the scope of accounting processes,
    Assist with ad-hoc projects
    Support the process of closing and reporting financial results
    Other ad-hoc duties at the request of the AP Leader
    Cover for other Accounts Payable staff while on leave to ensure service levels and processing timescales are met

Nasze wymagania

    Experience in Finance and Accounting appreciated,
    Finance/Accounting Studied appreciated,
    Ability to work independently and meet tight deadlines,
    Fluent English,
    Good communication skills,
    Very good knowledge of MS Office (in particular Excel),
    Willing to learn and develop knowledge and skills.

Mile widziane

    French language skills will be a plus
    Professional experience in SSC or in the field of accounting will be appreciated,"""

    analysis = analyze_fit(job_description, cv_text)
    print(json.dumps(analysis, indent=2, ensure_ascii=False))
