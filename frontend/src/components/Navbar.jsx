import React from 'react';

export default function Navbar({ activeView = 'single', setActiveView, batchCount = 0 }) {
  return (
    <header className="app-header">
      <div className="brand-section">
        <div className="brand-badge">⚡</div>
        <div>
          <h1 className="brand-title">We Assent</h1>
          <span className="brand-subtitle">
            Telugu ➔ English Document Intelligence & Translation Studio
          </span>
        </div>
      </div>

      <nav className="header-nav-tabs" role="tablist" aria-label="Workspace View">
        <button
          type="button"
          role="tab"
          aria-selected={activeView === 'single'}
          className={`header-tab-btn ${activeView === 'single' ? 'active' : ''}`}
          onClick={() => setActiveView && setActiveView('single')}
        >
          <span>📄</span>
          <span>Single Document</span>
        </button>

        <button
          type="button"
          role="tab"
          aria-selected={activeView === 'batch'}
          className={`header-tab-btn ${activeView === 'batch' ? 'active' : ''}`}
          onClick={() => setActiveView && setActiveView('batch')}
        >
          <span>📚</span>
          <span>Batch Processing</span>
          {batchCount > 0 && <span className="tab-pill-badge">{batchCount}</span>}
        </button>
      </nav>
    </header>
  );
}
