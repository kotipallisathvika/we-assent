import React from 'react';

export default function ActionToolbar({
  result,
  onDownloadSourcePdf,
  onDownloadTargetPdf,
  onExportCombinedPdf,
  onExportDocx,
  onExportStampedDocx,
  onExportStampedPdf,
  onExportJson,
  onClear,
}) {
  const isLegal = Boolean(result?.is_legal_agreement && result?.legal_analysis);
  const hasResult = Boolean(result);

  return (
    <section className="action-toolbar" aria-label="Document Export Toolbar">
      <div className="toolbar-group">
        <button
          type="button"
          className="btn-primary"
          style={{ background: 'linear-gradient(135deg, #059669 0%, #10b981 100%)' }}
          onClick={onDownloadSourcePdf}
          disabled={!hasResult}
          title="Download Standalone Telugu Source Document as PDF (.pdf)"
        >
          <span>📄</span>
          <span>Telugu PDF</span>
        </button>

        <button
          type="button"
          className="btn-primary"
          style={{ background: 'linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%)' }}
          onClick={onDownloadTargetPdf}
          disabled={!hasResult}
          title="Download Standalone Polished English Translation as PDF (.pdf)"
        >
          <span>📄</span>
          <span>English PDF</span>
        </button>

        <button
          type="button"
          className="btn-secondary"
          onClick={onExportDocx}
          disabled={!hasResult}
          title="Download Bilingual Executive Word Report (.docx)"
        >
          <span>📝</span>
          <span>Word Report (.docx)</span>
        </button>

        <button
          type="button"
          className="btn-secondary"
          onClick={onExportCombinedPdf}
          disabled={!hasResult}
          title="Download Combined Bilingual Side-by-Side PDF Report"
        >
          <span>📑</span>
          <span>Combined Report</span>
        </button>

        {isLegal && (
          <>
            <button
              type="button"
              className="btn-stamp"
              onClick={onExportStampedDocx}
            >
              <span>📜</span>
              <span>Export ₹100 Stamped Deed (.docx)</span>
            </button>
            <button
              type="button"
              className="btn-stamp"
              onClick={onExportStampedPdf}
            >
              <span>📄</span>
              <span>Export Stamped PDF (.pdf)</span>
            </button>
          </>
        )}
      </div>

      <div className="toolbar-group">
        <button
          type="button"
          className="btn-secondary"
          onClick={onExportJson}
          disabled={!hasResult}
        >
          <span>⚙️</span>
          <span>Metadata JSON</span>
        </button>
        <button
          type="button"
          className="btn-secondary"
          onClick={onClear}
        >
          <span>🗑️</span>
          <span>Clear Studio</span>
        </button>
      </div>
    </section>
  );
}
