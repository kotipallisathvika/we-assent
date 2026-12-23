# We Assent • Project Architecture Guide

Simple flowchart and architecture overview of the Telugu-to-English Document Studio.

---

## 1. Project Workflow Flowchart

```
[ 1. User Uploads Document ]
  (PDF, Word .docx, PNG, JPG, WebP)
             │
             ▼
[ 2. Preprocess & Deskew ]
  (Auto-rotate tilt, enhance contrast)
             │
             ▼
[ 3. Telugu OCR Engine ]
  ├── Option A: Sarvam AI Vision (Handwritten & Deeds)
  └── Option B: EasyOCR (100% Offline Local)
             │
             ▼
[ 4. Telugu Text Cleaning ]
  (Fix Unicode, spelling, and broken ligatures)
             │
             ▼
[ 5. English Translation ]
  ├── Sarvam Translate (Cloud)
  ├── MarianMT (Offline Fallback)
  └── Contextual Grammar & Legal Polish
             │
             ▼
[ 6. Dual-Pane Studio & Export ]
  ├── Side-by-Side Telugu & English Editor
  ├── Sentence Alignment Cards
  ├── ₹100 Non-Judicial Stamped Deed
  └── Export: Word (.docx), PDF, JSON
```

---

## 2. Interactive Flowchart (Mermaid)

```mermaid
flowchart TD
    A[1. Upload Document] --> B[2. Preprocess & Deskew]
    B --> C{3. Select OCR Engine}
    C -->|Cloud Mode| D[Sarvam AI Vision]
    C -->|Offline Mode| E[EasyOCR Local]
    D --> F[4. Telugu Text Cleaning]
    E --> F
    F --> G[5. English Translation]
    G --> H[6. Dual-Pane Studio]
    H --> I[7. Export: Word / PDF / Stamped Deed]
```

---

## 3. Step-by-Step Workflow

1. **Upload Document**: User uploads a Telugu scanned PDF, digital document, or image.
2. **Preprocess**: Automatically straightens tilted pages and improves contrast for faded ink.
3. **OCR Extraction**: Converts Telugu handwriting or printed text into digital text.
4. **Text Cleaning**: Automatically heals broken Telugu letters and fixes OCR typos.
5. **English Translation**: Translates Telugu sentences into natural, fluent English.
6. **Dual-Pane Studio**: Displays Telugu source on the left and English translation on the right.
7. **Export**: Downloads the results as a Bilingual Word file (`.docx`), Print PDF, or ₹100 Stamped Deed.

---

## 4. Key Technologies

| Layer | Technologies Used |
| :--- | :--- |
| **Frontend** | React 18, Vite, Vanilla CSS |
| **Backend API** | Flask 3.1, Flask-CORS, Python 3.11 |
| **Database** | PostgreSQL 16/18, SQLAlchemy 2.0 ORM, psycopg2-binary |
| **OCR Engines** | Sarvam AI Sovereign Vision 2.1, EasyOCR (PyTorch) |
| **Translation** | Sarvam Translate API, MarianMT (Helsinki-NLP) |
| **File Parsers** | PyMuPDF, python-docx, Pillow, OpenCV |
| **Exporters** | python-docx (Word Deeds), ReportLab / PyMuPDF (PDF) |
