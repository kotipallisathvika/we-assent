import React from 'react';

export default function StampPreview({ legalData, onDownloadWord, onDownloadPdf }) {
  if (!legalData) return null;

  const vendor = legalData.vendor || {};
  const vendee = legalData.vendee || {};
  const fin = legalData.financials || {};

  return (
    <div className="stamp-preview-container">
      <div className="stamp-header-mock">
        <h3>GOVERNMENT OF INDIA • NON-JUDICIAL ₹100</h3>
        <p style={{ fontSize: '0.75rem', marginTop: '0.2rem' }}>
          GOVERNMENT OF ANDHRA PRADESH / TELANGANA
        </p>
      </div>

      <div className="stamp-body-text">
        <h4 style={{ textAlign: 'center', marginBottom: '1rem', color: '#1e3a8a' }}>
          AGREEMENT OF SALE
        </h4>
        <p>
          This Agreement of Sale is executed between{' '}
          <strong>{vendor.name || 'Vendor'}</strong> (Vendor) and{' '}
          <strong>{vendee.name || 'Vendee'}</strong> (Vendee) for a total consideration of{' '}
          <strong>₹{fin.total_amount_formatted || fin.total_amount || '0'}</strong>.
        </p>
        <p style={{ marginTop: '0.8rem' }}>
          An advance payment of{' '}
          <strong>₹{fin.advance_amount_formatted || fin.advance_amount || '0'}</strong> has been
          acknowledged by the Vendor.
        </p>
      </div>

      <div style={{ marginTop: '1.5rem', display: 'flex', gap: '0.75rem', justifyContent: 'center' }}>
        <button type="button" className="btn-stamp" onClick={onDownloadWord}>
          <span>📥</span>
          <span>Download Word (.docx)</span>
        </button>
        <button type="button" className="btn-stamp" onClick={onDownloadPdf}>
          <span>📄</span>
          <span>Download PDF (.pdf)</span>
        </button>
      </div>
    </div>
  );
}
