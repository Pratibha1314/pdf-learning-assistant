# PDF Learning Assistant

## Project Overview
Upload any PDF (notes, a textbook chapter, an article) and get back:
- A concise summary
- A list of key terms
- Exam-style important questions
- An **adaptive quiz** — question difficulty adjusts based on whether you
  answer correctly, and at the end you get a list of topics to review based
  on what you actually got wrong.

Built for the Abeyaantrix Edusoft Innovation Challenge (Round 2), Category A
- Challenge 3 (PDF Learning Assistant).

## Technologies Used
- **Streamlit** — web UI and app framework
- **pdfplumber** — PDF text extraction
- **Google Gemini API** (`gemini-2.5-flash`) — AI generation of summary,
  keywords, questions, and quiz
- **SQLite** — stores user accounts and upload history
- **python-dotenv** — keeps the API key out of source code

## Folder Structure
```
pdf-learning-assistant/
├── app.py            # Main entry point - wires everything together
├── auth.py           # Login form and session handling
├── database.py        # SQLite setup, user auth, upload history
├── pdf_utils.py       # PDF text extraction
├── ai_utils.py        # Gemini API call + prompt
├── quiz_logic.py       # Adaptive quiz logic (the "wow factor")
├── requirements.txt
├── .env.example       # Template for your API key
└── .gitignore
```

## Installation Steps
1. Clone this repository and open the folder.
2. Create and activate a virtual environment:
   ```
   python -m venv venv
   venv\Scripts\activate      # Windows
   source venv/bin/activate   # Mac/Linux
   ```
3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
4. Get a free Gemini API key at https://aistudio.google.com (no credit card
   required), then copy `.env.example` to `.env` and paste your key in:
   ```
   GEMINI_API_KEY=your_actual_key_here
   ```

## Execution Instructions
```
streamlit run app.py
```
This opens the app in your browser (usually at `localhost:8501`).

**Demo login:** username `student`, password `password123`
(seeded automatically the first time the app runs)

## How the Adaptive Quiz Works
Each quiz question is tagged with a difficulty (easy/medium/hard) and a
topic. Starting at medium difficulty:
- A correct answer moves the next question up one difficulty level.
- A wrong answer moves it down one level, and the topic is logged.
At the end, the app lists every topic the user got wrong at least once,
giving a quick "what to review" summary instead of just a raw score.
