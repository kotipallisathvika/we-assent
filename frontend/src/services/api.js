/**
 * We Assent - React API Service
 * Handles communication with Flask backend endpoints.
 */

// Empty base URL allows relative requests to work seamlessly with Vite proxy or production serving
const API_BASE = '';

export const api = {
  /**
   * Fetches backend health status, hardware acceleration, and Sarvam configuration.
   */
  async getHealth() {
    try {
      const res = await fetch(`${API_BASE}/api/health`);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      return await res.json();
    } catch (err) {
      console.warn('Backend health check error:', err);
      return { status: 'offline', error: err.message };
    }
  },

  /**
   * Fetches list of demo sample documents.
   */
  async getSamples() {
    const res = await fetch(`${API_BASE}/api/samples`);
    if (!res.ok) throw new Error(`Failed to load samples: ${res.statusText}`);
    return await res.json();
  },

  /**
   * Fetches saved document history from PostgreSQL.
   */
  async getDocuments({ limit = 50, offset = 0, search = '' } = {}) {
    const params = new URLSearchParams({ limit, offset });
    if (search) params.append('search', search);
    const res = await fetch(`${API_BASE}/api/documents?${params.toString()}`);
    if (!res.ok) throw new Error(`Failed to load documents: ${res.statusText}`);
    return await res.json();
  },

  /**
   * Fetches a specific document from PostgreSQL by ID.
   */
  async getDocument(docId) {
    const res = await fetch(`${API_BASE}/api/documents/${docId}`);
    if (!res.ok) throw new Error(`Document #${docId} not found`);
    return await res.json();
  },

  /**
   * Deletes a document from PostgreSQL by ID.
   */
  async deleteDocument(docId) {
    const res = await fetch(`${API_BASE}/api/documents/${docId}`, {
      method: 'DELETE',
    });
    if (!res.ok) throw new Error(`Failed to delete document #${docId}`);
    return await res.json();
  },

  /**
   * Processes a sample document directly by filename.
   */
  async processSample(filename, { translateToEnglish = true, documentMode = 'sarvam', sarvamApiKey = '' } = {}) {
    const params = new URLSearchParams({
      translate_to_english: translateToEnglish,
      document_mode: documentMode,
    });
    if (sarvamApiKey) {
      params.append('sarvam_api_key', sarvamApiKey);
    }

    const res = await fetch(`${API_BASE}/api/samples/${encodeURIComponent(filename)}/process?${params.toString()}`, {
      method: 'POST',
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(err.detail || 'Sample processing failed');
    }
    return await res.json();
  },

  /**
   * Uploads and processes a local document file (PDF, DOCX, PNG, JPG, TIFF, WebP).
   */
  async processDocument(file, {
    translateToEnglish = true,
    documentMode = 'sarvam',
    translationMethod = 'auto',
    forceOcr = false,
    enableDeskew = true,
    enableContrast = true,
    sarvamApiKey = '',
  } = {}) {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('translate_to_english', translateToEnglish);
    formData.append('document_mode', documentMode);
    formData.append('translation_method', translationMethod);
    formData.append('force_ocr', forceOcr);
    formData.append('enable_deskew', enableDeskew);
    formData.append('enable_contrast', enableContrast);

    if (sarvamApiKey) {
      formData.append('sarvam_api_key', sarvamApiKey);
    }

    const headers = {};
    if (sarvamApiKey) {
      headers['X-Sarvam-Key'] = sarvamApiKey;
    }

    const res = await fetch(`${API_BASE}/api/process`, {
      method: 'POST',
      headers,
      body: formData,
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(err.detail || `Server error (${res.status})`);
    }
    return await res.json();
  },

  /**
   * Translates arbitrary Telugu/English text.
   */
  async translateText(text, { method = 'auto', sarvamApiKey = '' } = {}) {
    const headers = { 'Content-Type': 'application/json' };
    if (sarvamApiKey) {
      headers['X-Sarvam-Key'] = sarvamApiKey;
    }

    const res = await fetch(`${API_BASE}/api/translate`, {
      method: 'POST',
      headers,
      body: JSON.stringify({
        text,
        method,
        auto_polish: true,
        enable_legal_ai: true,
      }),
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(err.detail || 'Translation failed');
    }
    return await res.json();
  },

  /**
   * Suggests smart AI word replacements / OCR typo corrections for Telugu or English.
   */
  async suggestWord(word, contextSentence = '', language = 'te', sarvamApiKey = '') {
    const headers = { 'Content-Type': 'application/json' };
    if (sarvamApiKey) {
      headers['X-Sarvam-Key'] = sarvamApiKey;
    }

    const res = await fetch(`${API_BASE}/api/translate/suggest-word`, {
      method: 'POST',
      headers,
      body: JSON.stringify({
        word,
        context_sentence: contextSentence,
        language,
      }),
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(err.detail || 'Word suggestion failed');
    }
    return await res.json();
  },

  /**
   * Proofreads Telugu text to correct OCR reading typos and grammar errors.
   */
  async proofreadGrammar(text, sarvamApiKey = '') {
    const headers = { 'Content-Type': 'application/json' };
    if (sarvamApiKey) {
      headers['X-Sarvam-Key'] = sarvamApiKey;
    }

    const res = await fetch(`${API_BASE}/api/translate/proofread-grammar`, {
      method: 'POST',
      headers,
      body: JSON.stringify({ text }),
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(err.detail || 'Grammar proofreading failed');
    }
    return await res.json();
  },

  /**
   * Triggers download of an executive bilingual Word (.docx) report.
   */
  async downloadExecutiveDocx(filename, text, metadata = {}, translation = null) {
    const res = await fetch(`${API_BASE}/api/export/docx`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        filename,
        text,
        metadata,
        translation,
      }),
    });

    if (!res.ok) throw new Error('Failed to generate Word report');
    const blob = await res.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${filename.replace(/\.[^/.]+$/, '')}_Report.docx`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    window.URL.revokeObjectURL(url);
  },

  /**
   * Triggers download of an executive bilingual PDF (.pdf) report.
   */
  async downloadExecutivePdf(filename, text, metadata = {}, translation = null) {
    const res = await fetch(`${API_BASE}/api/export/pdf`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        filename,
        text,
        metadata,
        translation,
      }),
    });

    if (!res.ok) throw new Error('Failed to generate PDF report');
    const blob = await res.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${filename.replace(/\.[^/.]+$/, '')}_Report.pdf`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    window.URL.revokeObjectURL(url);
  },

  /**
   * Triggers download of a single pane formatted PDF (Telugu source or English translation).
   */
  async downloadSinglePdf(title, text, language = 'en') {
    const res = await fetch(`${API_BASE}/api/export/single-pdf`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        title,
        text,
        language,
      }),
    });

    if (!res.ok) throw new Error('Failed to generate single PDF');
    const blob = await res.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${title.replace(/\.[^/.]+$/, '').replace(/\s+/g, '_')}.pdf`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    window.URL.revokeObjectURL(url);
  },

  /**
   * Triggers download of ₹100 Stamped Paper Sale Deed Word (.docx).
   */
  async downloadStampedDocx(legalData) {
    const res = await fetch(`${API_BASE}/api/legal/export-docx`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(legalData || {}),
    });

    if (!res.ok) throw new Error('Failed to generate stamped DOCX deed');
    const blob = await res.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'Stamped_Sale_Deed_English.docx';
    document.body.appendChild(a);
    a.click();
    a.remove();
    window.URL.revokeObjectURL(url);
  },

  /**
   * Triggers download of authentic ₹100 Stamped Paper Sale Deed PDF (.pdf).
   */
  async downloadStampedPdf(legalData) {
    const res = await fetch(`${API_BASE}/api/legal/export-pdf`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(legalData || {}),
    });

    if (!res.ok) throw new Error('Failed to generate stamped PDF deed');
    const blob = await res.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'Stamped_Sale_Deed_English.pdf';
    document.body.appendChild(a);
    a.click();
    a.remove();
    window.URL.revokeObjectURL(url);
  },

  /**
   * Downloads a ZIP archive of all processed batch documents.
   */
  async downloadBatchZip(items, zipName = 'we_assent_batch_export.zip') {
    const res = await fetch(`${API_BASE}/api/export/batch-zip`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ items, zip_name: zipName }),
    });

    if (!res.ok) throw new Error('Failed to generate batch ZIP archive');
    const blob = await res.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = zipName;
    document.body.appendChild(a);
    a.click();
    a.remove();
    window.URL.revokeObjectURL(url);
  },

  /**
   * Downloads a combined executive PDF report compiling all batch documents.
   */
  async downloadBatchPdf(items, title = 'We Assent - Batch Document Intelligence Report', pdfName = 'we_assent_batch_report.pdf') {
    const res = await fetch(`${API_BASE}/api/export/batch-pdf`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ items, title, filename: pdfName }),
    });

    if (!res.ok) throw new Error('Failed to generate combined batch PDF report');
    const blob = await res.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = pdfName;
    document.body.appendChild(a);
    a.click();
    a.remove();
    window.URL.revokeObjectURL(url);
  },
};
