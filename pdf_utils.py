"""
pdf_utils.py
------------
Just one job: take an uploaded PDF and pull the plain text out of it.
Separated into its own file so if you ever swap the PDF library later,
you only change this one place.
"""

import pdfplumber


def extract_text_from_pdf(uploaded_file):
    """
    Takes a Streamlit uploaded file object and returns the extracted text.
    Raises ValueError if no readable text is found (e.g. a scanned/image-only PDF).
    """
    text = ""

    with pdfplumber.open(uploaded_file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"

    text = text.strip()

    if not text:
        raise ValueError(
            "No readable text found in this PDF. It may be a scanned image "
            "rather than real text - try a different file."
        )

    return text
