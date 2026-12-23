# We Assent • React + Vite Frontend Studio

Modern, responsive web studio for Indic document extraction, Telugu handwriting recognition (Sarvam AI Vision), legal agreement intelligence, and neural translation.

## Quick Start

### 1. Development Mode (Hot Reloading)
```bash
npm install
npm run dev
```
Runs at `http://localhost:5173` with Vite proxy forwarding `/api` to the Flask backend at `http://127.0.0.1:8000`.

### 2. Production Build
```bash
npm run build
```
Generates production-optimized SPA bundle in `frontend/dist/`, which is directly served by Flask on `http://127.0.0.1:8000/`.

### 3. Linting
```bash
npx oxlint
```

## Architecture
- **Framework**: React 18 + Vite
- **Styling**: Vanilla CSS Design System with Outfit, Plus Jakarta Sans, and Noto Sans Telugu typography
- **Components**:
  - `Navbar.jsx`: Hardware status, GPU & Sarvam AI availability badges
  - `SampleBar.jsx`: 1-click test document demos
  - `Controls.jsx`: Engine switcher (`EasyOCR` vs `Sarvam AI Vision`) & API key input
  - `Dropzone.jsx`: Drag-and-drop document uploader with progress animation
  - `DualPaneStudio.jsx`: Bilingual side-by-side editor with real-time word/character metrics
  - `LegalEntities.jsx`: Contract entity breakdown (Vendor, Vendee, Price, Boundary Schedule)
  - `StampPreview.jsx`: ₹100 Indian Non-Judicial Pink Stamp Paper preview & download triggers
  - `ActionToolbar.jsx`: Export to Word (.docx), ₹100 Stamped Word, Stamped PDF, and JSON
