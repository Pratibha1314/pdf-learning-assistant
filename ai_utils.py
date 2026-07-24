"""
ai_utils.py
-----------
This is the "AI integration" piece the challenge asks for. One prompt asks
Gemini for everything we need (summary, keywords, important questions, and a
10-question quiz) and gets it back as structured JSON - one API call instead
of four, which means fewer things that can go wrong.
"""

import json
import google.generativeai as genai

PROMPT_TEMPLATE = """
You are a study assistant. Read the following document text and return ONLY
a valid JSON object (no markdown formatting, no code fences, no extra
commentary) with exactly this structure:

{{
  "summary": "A concise 4-6 sentence summary of the document",
  "keywords": ["8 to 10 key terms from the document"],
  "important_questions": ["5 exam-style questions based on this content"],
  "quiz": [
    {{
      "question": "question text",
      "options": ["option A", "option B", "option C", "option D"],
      "correct_answer": "the exact text of the correct option",
      "difficulty": "easy",
      "topic": "short topic tag this question belongs to"
    }}
  ]
}}

Generate exactly 10 quiz questions total: about 3 "easy", 4 "medium", and 3
"hard" (use only these three exact words for difficulty).

Document text:
\"\"\"
{document_text}
\"\"\"
"""


# Google periodically retires older model names for new API keys (this is
# what caused the "no longer available to new users" error). Trying a short
# list in order means the app keeps working even if one name stops being
# available, without needing a manual code change.
CANDIDATE_MODELS = ["gemini-2.5-flash-lite", "gemini-2.0-flash", "gemini-flash-latest", "gemini-1.5-flash"]


def generate_study_materials(document_text, api_key):
    """Sends the document text to Gemini and returns a parsed dict of results."""
    genai.configure(api_key=api_key)

    # Very long PDFs are trimmed so the request stays fast and reliable.
    trimmed_text = document_text[:15000]
    prompt = PROMPT_TEMPLATE.format(document_text=trimmed_text)

    response = None
    last_error = None
    for model_name in CANDIDATE_MODELS:
        try:
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(prompt)
            break
        except Exception as e:
            last_error = e
            continue

    if response is None:
        raise ValueError(f"None of the available Gemini models worked for this key. Last error: {last_error}")

    raw_text = response.text.strip()

    # Gemini sometimes wraps its JSON in ```json ... ``` even when told not to.
    # This strips that off before we try to parse it.
    if raw_text.startswith("```"):
        raw_text = raw_text.strip("`")
        if raw_text.startswith("json"):
            raw_text = raw_text[4:]

    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError:
        raise ValueError(
            "The AI didn't return valid data. This can happen occasionally - "
            "try uploading the PDF again."
        )

    return data