# We Assent

We Assent is a legal-agreement processing application with a Python backend and a React/Vite frontend. It supports document extraction, OCR, translation, agreement processing, and export workflows.

## Project structure

- `backend/` – API routes, document parsing, OCR, translation, database, and export services
- `frontend/` – React/Vite user interface
- `main.py` – application entry point

## Backend setup

Create and activate a virtual environment, then install dependencies:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Start the backend with:

```bash
python main.py
```

## Frontend setup

```bash
cd frontend
npm install
npm run dev
```

## Configuration

Keep credentials and API keys in a local `.env` file. Do not commit secrets; `.env` files are ignored by Git.

## License

Add the project license here before distributing the application.
