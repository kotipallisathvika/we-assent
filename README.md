# We Assent

We Assent is a web application for processing legal agreements. It combines document extraction, OCR, translation, legal-entity handling, and document export in one workflow.

## Main features

- Upload and process PDF, DOCX, and image files
- Extract text from documents using parsers and OCR
- Translate extracted content
- Process legal-agreement information and entities
- Export processed content to DOCX and PDF
- React-based frontend with a Python backend API

## Technology stack

- **Frontend:** React, Vite, JavaScript
- **Backend:** Python
- **Document processing:** PDF/DOCX parsers and OCR services
- **Data layer:** Database models and repository services

## Repository structure

```text
We Assent/
├── backend/       # API, parsers, OCR, translation, database, and export services
├── frontend/      # React/Vite user interface
├── main.py        # Application entry point
├── requirements.txt
└── package.json
```

## Prerequisites

Install the following before starting:

- Python 3.10 or newer
- Node.js and npm
- Git

## Backend installation and startup

From the project root:

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install Python dependencies and start the backend:

```bash
pip install -r requirements.txt
python main.py
```

## Frontend installation and startup

Open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local URL shown by Vite in your browser.

## Environment variables

Store API keys, database credentials, and other secrets in a local `.env` file. Never commit secrets to GitHub. Environment files are excluded through `.gitignore`.

## Development notes

- Keep frontend and backend running in separate terminals.
- Add new API endpoints under `backend/api/routes/`.
- Add document-processing logic under `backend/parsers/` or `backend/services/`.
- Add UI components under `frontend/src/components/`.

## Repository

https://github.com/kotipallisathvika/we-assent

## License

Add the appropriate project license before production or public distribution.
