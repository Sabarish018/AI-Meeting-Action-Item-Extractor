# AI Meeting Action-Item Extractor

## Project Overview
The AI Meeting Action-Item Extractor is a Python-based application that converts meeting transcripts into structured action items.

It uses Google Gemini AI to identify:
- Task Owner
- Task Description
- Deadline

A rule-based extraction system provides backup functionality when the Gemini API is unavailable.

## Features
- Upload meeting transcripts in TXT format.
- Paste meeting conversations directly.
- Extract action items using Gemini AI.
- Rule-based fallback extraction.
- Highlight missing owners and deadlines.
- Display extraction results in a table.
- Download results as CSV.

## Technologies
- Python
- Google Gemini API
- Streamlit
- Pandas
- Regular Expressions

## How to Run

1. Activate the virtual environment.
2. Install the required dependencies.
3. Configure your Gemini API key in the `.env` file.
4. Run:

`streamlit run streamlit_app.py`

5. Open the local URL displayed in the terminal.

## Project Type
Final-Year Mechanical Engineering Minor Project