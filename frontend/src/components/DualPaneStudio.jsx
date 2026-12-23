import React, { useState } from 'react';
import LegalEntities from './LegalEntities';
import SentenceCards from './SentenceCards';
import StampPreview from './StampPreview';
import { api } from '../services/api';

export default function DualPaneStudio({
  result,
  sourceText,
  setSourceText,
  targetText,
  setTargetText,
  onTranslate,
  isTranslating = false,
  filePreview,
  onViewImage,
  onCopySource,
  onCopyTarget,
  onDownloadSourceTxt,
  onDownloadTargetTxt,
  onDownloadSourcePdf,
  onDownloadTargetPdf,
  onDownloadStampedDocx,
  onDownloadStampedPdf,
}) {
  const [activeTab, setActiveTab] = useState('full-text');
  const [isProofreading, setIsProofreading] = useState(false);
  const [grammarNotice, setGrammarNotice] = useState(null);

  const fileName = filePreview?.name || result?.file_name || 'No Document Loaded';
  const totalPages = result?.total_pages || (result ? 1 : 0);
  const extractionMethod =
    result?.extraction_method === 'sarvam_indic_vision'
      ? 'Sarvam Vision 2.1 🇮🇳'
      : result
      ? 'Offline Engine'
      : 'Engine Ready';
  const processingTime = result?.processing_time_seconds || 0;
  const translation = result?.translation || {};
  const isLegal = Boolean(result?.is_legal_agreement && result?.legal_analysis);

  // Compute text metrics
  const srcWords = sourceText.trim() ? sourceText.trim().split(/\s+/).length : 0;
  const srcChars = sourceText.length;
  const trgWords = targetText.trim() ? targetText.trim().split(/\s+/).length : 0;
  const trgChars = targetText.length;

  const isImage = filePreview?.type === 'image';
  const isPdf = filePreview?.type === 'pdf';

  const handleProofreadGrammar = async () => {
    if (!sourceText?.trim() || isProofreading) return;
    setIsProofreading(true);
    setGrammarNotice(null);
    try {
      const res = await api.proofreadGrammar(sourceText);
      if (res.corrected_text && res.corrected_text !== sourceText) {
        setSourceText(res.corrected_text);
        if (targetText) setTargetText('');
        setGrammarNotice('✅ Grammar & spelling mistakes corrected!');
      } else {
        setGrammarNotice('✓ Telugu grammar and spelling are already accurate.');
      }
    } catch (err) {
      console.warn('Grammar proofreading error:', err);
      setGrammarNotice('⚠️ Could not check grammar: ' + err.message);
    } finally {
      setIsProofreading(false);
      setTimeout(() => setGrammarNotice(null), 4000);
    }
  };

  return (
    <div className="studio-grid">
      {/* Left Pane: Telugu Source Text */}
      <section className="studio-pane" id="sourcePane">
        <div className="pane-header">
          <div className="pane-title-group">
            <span className="badge-tag telugu">Telugu Source</span>
            <h3 className="pane-title" title={fileName}>{fileName}</h3>
            {totalPages > 0 && <span className="badge-tag">{totalPages} pg</span>}
            {result?.unclear_words && result.unclear_words.length > 0 && (
              <span className="badge-tag" style={{ background: '#fef3c7', color: '#b45309', border: '1px solid #fde68a' }} title={result.unclear_words.join(', ')}>
                ⚠️ {result.unclear_words.length} Review Needed
              </span>
            )}
          </div>
          <div className="pane-actions">
            {/* Fix Grammar Button */}
            <button
              type="button"
              className="icon-btn highlight-grammar"
              onClick={handleProofreadGrammar}
              disabled={isProofreading || !sourceText?.trim()}
              title="AI Grammar & Spelling Check: Fix Telugu OCR typos and grammar mistakes"
            >
              <span>{isProofreading ? '⏳' : '✨'}</span>
              <span>{isProofreading ? 'Fixing...' : 'Fix Grammar'}</span>
            </button>
            {/* Translate Button for Latest Edited Telugu Text */}
            <button
              type="button"
              className="icon-btn highlight-translate"
              onClick={onTranslate}
              disabled={isTranslating || !sourceText?.trim()}
              title="Translate latest edited Telugu text into English"
            >
              <span>{isTranslating ? '⏳' : '🔄'}</span>
              <span>{isTranslating ? 'Translating...' : 'Translate'}</span>
            </button>

            {/* View Image Button right in header when an image/document is loaded */}
            {filePreview && (isImage || isPdf) && (
              <button
                type="button"
                className="icon-btn highlight-view"
                onClick={onViewImage}
                title={isImage ? 'View Original Uploaded Image in Lightbox' : 'View Original Document in Lightbox'}
              >
                <span>👁️</span>
                <span>{isImage ? 'View Image' : 'View Document'}</span>
              </button>
            )}

            <button
              type="button"
              className="icon-btn"
              onClick={onCopySource}
              title="Copy Telugu Source Text"
            >
              <span>📋</span>
              <span>Copy</span>
            </button>
            <button
              type="button"
              className="icon-btn"
              onClick={onDownloadSourceTxt}
              title="Download Source Text (.txt)"
            >
              <span>💾</span>
              <span>.txt</span>
            </button>
            <button
              type="button"
              className="icon-btn"
              onClick={onDownloadSourcePdf}
              title="Download Source Document as PDF (.pdf)"
            >
              <span>📄</span>
              <span>PDF</span>
            </button>
          </div>
        </div>

        {grammarNotice && (
          <div style={{ padding: '7px 16px', background: 'rgba(37, 99, 235, 0.08)', borderBottom: '1px solid rgba(37, 99, 235, 0.2)', fontSize: '0.85rem', color: '#1d4ed8', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <span>{grammarNotice}</span>
          </div>
        )}

        {result?.unclear_words && result.unclear_words.length > 0 && (
          <div style={{ padding: '8px 16px', background: 'rgba(245, 158, 11, 0.08)', borderBottom: '1px solid rgba(245, 158, 11, 0.2)', fontSize: '0.85rem', color: '#b45309', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <span>⚠️ <strong>Words Requiring Review:</strong> Marked {result.unclear_words.length} unclear word(s) as [unclear]: {result.unclear_words.map(w => `"${w}"`).join(', ')}</span>
          </div>
        )}

        <div className="pane-content telugu-font">
          <textarea
            className="text-editor"
            value={sourceText}
            onChange={(e) => {
              setSourceText(e.target.value);
              if (targetText) setTargetText('');
            }}
            placeholder="Extracted Telugu source text will appear here..."
          />
        </div>

        <div className="pane-footer">
          <span>
            {srcWords} words • {srcChars} chars • {processingTime}s
          </span>
          <span>{extractionMethod}</span>
        </div>
      </section>

      {/* Right Pane: English Target & Intelligence */}
      <section className="studio-pane" id="targetPane">
        <div className="pane-header">
          <div className="pane-title-group">
            <span className="badge-tag english">English Translation</span>
            <span className="badge-tag">{translation.engine_used || 'Auto Neural'}</span>
          </div>
          <div className="pane-actions">
            <button
              type="button"
              className="icon-btn highlight-translate"
              onClick={onTranslate}
              disabled={isTranslating || !sourceText?.trim()}
              title="Translate latest Telugu text into English"
            >
              <span>{isTranslating ? '⏳' : '🔄'}</span>
              <span>{isTranslating ? 'Translating...' : (targetText ? 'Re-translate' : 'Translate')}</span>
            </button>
            <button
              type="button"
              className="icon-btn"
              onClick={onCopyTarget}
              title="Copy English Translation"
            >
              <span>📋</span>
              <span>Copy</span>
            </button>
            <button
              type="button"
              className="icon-btn"
              onClick={onDownloadTargetTxt}
              title="Download Translation (.txt)"
            >
              <span>💾</span>
              <span>.txt</span>
            </button>
            <button
              type="button"
              className="icon-btn"
              onClick={onDownloadTargetPdf}
              title="Download English Translation as PDF (.pdf)"
            >
              <span>📄</span>
              <span>PDF</span>
            </button>
          </div>
        </div>

        {/* Tab Navigation */}
        <nav className="tab-bar">
          <button
            type="button"
            className={`tab-btn ${activeTab === 'full-text' ? 'active' : ''}`}
            onClick={() => setActiveTab('full-text')}
          >
            <span>📝 English Draft</span>
          </button>
          <button
            type="button"
            className={`tab-btn ${activeTab === 'sentences' ? 'active' : ''}`}
            onClick={() => setActiveTab('sentences')}
          >
            <span>🔄 Sentence Alignment</span>
          </button>
          {isLegal && (
            <>
              <button
                type="button"
                className={`tab-btn ${activeTab === 'legal' ? 'active' : ''}`}
                onClick={() => setActiveTab('legal')}
              >
                <span>⚖️ Legal Agreement AI</span>
              </button>
              <button
                type="button"
                className={`tab-btn ${activeTab === 'stamp' ? 'active' : ''}`}
                onClick={() => setActiveTab('stamp')}
              >
                <span>📜 ₹100 Stamped Deed</span>
              </button>
            </>
          )}
        </nav>

        <div className="pane-content">
          {activeTab === 'full-text' && (
            <>
              {sourceText?.trim() && !targetText && (
                <div className="translate-prompt-card">
                  <div className="translate-prompt-content">
                    <span className="translate-prompt-icon">💡</span>
                    <div>
                      <p className="translate-prompt-title">Telugu source text ready</p>
                      <p className="translate-prompt-subtitle">
                        Previous translation cleared. Click <strong>Translate</strong> to translate the latest edited Telugu text.
                      </p>
                    </div>
                  </div>
                  <button
                    type="button"
                    className="translate-now-btn"
                    onClick={onTranslate}
                    disabled={isTranslating}
                  >
                    {isTranslating ? '⏳ Translating...' : '🔄 Translate Now'}
                  </button>
                </div>
              )}
              <textarea
                className="text-editor"
                value={targetText}
                onChange={(e) => setTargetText(e.target.value)}
                placeholder={
                  sourceText?.trim()
                    ? "Click 'Translate' above to generate English translation of the latest text..."
                    : "English neural translation will appear here..."
                }
              />
            </>
          )}


          {activeTab === 'sentences' && (
            <SentenceCards pairs={translation.line_pairs || []} />
          )}

          {activeTab === 'legal' && isLegal && (
            <LegalEntities legalData={result.legal_analysis} />
          )}

          {activeTab === 'stamp' && isLegal && (
            <StampPreview
              legalData={result.legal_analysis}
              onDownloadWord={onDownloadStampedDocx}
              onDownloadPdf={onDownloadStampedPdf}
            />
          )}
        </div>

        <div className="pane-footer">
          <span>
            {trgWords} words • {trgChars} chars
          </span>
          <span>Bilingual Precision Alignment</span>
        </div>
      </section>
    </div>
  );
}
