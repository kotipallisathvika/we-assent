import React from 'react';

export default function Controls({
  documentMode = 'sarvam',
  setDocumentMode,
  autoTranslate = true,
  setAutoTranslate,
}) {
  return (
    <section className="control-banner" aria-label="Processing Controls">
      <div className="mode-selector">
        <div className="segmented-control" role="group" aria-label="Document Mode">
          <button
            type="button"
            className={`segment-btn ${documentMode === 'sarvam' ? 'active' : ''}`}
            onClick={() => setDocumentMode && setDocumentMode('sarvam')}
            title="Sarvam AI Sovereign Engine - Cloud API for Telugu Handwriting, Poems & Legal Deeds"
          >
            <span>🌟</span>
            <span>Sarvam AI (Cloud)</span>
          </button>

          <button
            type="button"
            className={`segment-btn ${documentMode === 'local' ? 'active' : ''}`}
            onClick={() => setDocumentMode && setDocumentMode('local')}
            title="100% Offline Local Processing with EasyOCR and MarianMT (Best for Printed Text & Books)"
          >
            <span>⚡</span>
            <span>Offline Local (EasyOCR)</span>
          </button>
        </div>

        <div className="engine-options">
          <label className="checkbox-label" title="Automatically translate extracted Telugu text to English">
            <input
              type="checkbox"
              checked={autoTranslate}
              onChange={(e) => setAutoTranslate && setAutoTranslate(e.target.checked)}
            />
            <span>🔄 Auto-Translate to English</span>
          </label>
        </div>
      </div>
    </section>
  );
}
