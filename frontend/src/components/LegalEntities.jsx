import React from 'react';

export default function LegalEntities({ legalData }) {
  if (!legalData) return null;

  const vendor = legalData.vendor || {};
  const vendee = legalData.vendee || {};
  const fin = legalData.financials || {};
  const sch = legalData.schedule || {};

  return (
    <div>
      <div className="legal-card">
        <div className="legal-card-title">
          <span>📜</span>
          <span>{legalData.agreement_title || 'Agreement of Sale / Sale Deed'}</span>
        </div>
        <div className="entity-grid">
          <div className="entity-item">
            <div className="entity-key">Vendor (అమ్మకందారుడు)</div>
            <div className="entity-val">{vendor.name || 'N/A'}</div>
          </div>
          <div className="entity-item">
            <div className="entity-key">Vendee (కొనుగోలుదారుడు)</div>
            <div className="entity-val">{vendee.name || 'N/A'}</div>
          </div>
          <div className="entity-item">
            <div className="entity-key">Sale Consideration (మొత్తం వెల)</div>
            <div className="entity-val">
              ₹{fin.total_amount_formatted || fin.total_amount || 'N/A'}
            </div>
          </div>
          <div className="entity-item">
            <div className="entity-key">Advance Amount (బయానా)</div>
            <div className="entity-val">
              ₹{fin.advance_amount_formatted || fin.advance_amount || 'N/A'}
            </div>
          </div>
        </div>
      </div>

      <div className="legal-card">
        <div className="legal-card-title">
          <span>🗺️</span>
          <span>Property Schedule (చతుర్దిక్కుల సరిహద్దులు)</span>
        </div>
        <table className="boundary-table">
          <thead>
            <tr>
              <th>దిశ (Direction)</th>
              <th>సరిహద్దు (Boundary)</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>తూర్పు (East)</td>
              <td>{sch.east || 'N/A'}</td>
            </tr>
            <tr>
              <td>పడమర (West)</td>
              <td>{sch.west || 'N/A'}</td>
            </tr>
            <tr>
              <td>ఉత్తరం (North)</td>
              <td>{sch.north || 'N/A'}</td>
            </tr>
            <tr>
              <td>దక్షిణం (South)</td>
              <td>{sch.south || 'N/A'}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  );
}
