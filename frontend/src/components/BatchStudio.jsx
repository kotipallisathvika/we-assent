import React, { useRef } from 'react';

export default function BatchStudio({
  queue,
  onAddFiles,
  onClearQueue,
  onRemoveItem,
  onRetryItem,
  onViewItem,
  onDownloadZip,
  onDownloadCsv,
  onDownloadItemSourcePdf,
  onDownloadItemTargetPdf,
  isProcessingBatch,
}) {
  const fileInputRef = useRef(null);

  const totalFiles = queue.length;
  const completedCount = queue.filter((item) => item.status === 'completed').length;
  const inProgressCount = queue.filter((item) => item.status === 'processing').length;
  const queuedCount = queue.filter((item) => item.status === 'queued').length;
  const failedCount = queue.filter((item) => item.status === 'error').length;

  const percentComplete =
    totalFiles > 0 ? Math.round((completedCount / totalFiles) * 100) : 0;

  // File drag & drop handlers
  const handleDragOver = (e) => {
    e.preventDefault();
    e.stopPropagation();
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      onAddFiles(Array.from(e.dataTransfer.files));
    }
  };

  const handleFileInputChange = (e) => {
    if (e.target.files && e.target.files.length > 0) {
      onAddFiles(Array.from(e.target.files));
      e.target.value = '';
    }
  };

  // Helper formatting
  const formatSize = (bytes) => {
    if (!bytes && bytes !== 0) return '-';
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };

  const getExtBadge = (filename) => {
    const ext = filename.split('.').pop().toLowerCase();
    return `.${ext}`;
  };

  const getExtClass = (filename) => {
    const ext = filename.split('.').pop().toLowerCase();
    if (ext === 'pdf') return 'badge-pdf';
    if (ext.startsWith('doc')) return 'badge-doc';
    return 'badge-img';
  };

  return (
    <div className="batch-studio-container">
      {/* Top Batch Action Header */}
      <div className="batch-header-bar">
        <div className="batch-header-info">
          <h2 className="batch-title">Batch Document Processing Studio</h2>
        </div>

        <div className="batch-action-buttons">
          <button
            type="button"
            className="btn-batch-primary"
            onClick={onDownloadZip}
            disabled={completedCount === 0}
            title="Download all processed Telugu and English documents as a structured ZIP archive"
          >
            <span>📦</span>
            <span>Download All (ZIP Archive)</span>
          </button>

          <button
            type="button"
            className="btn-batch-secondary"
            onClick={onDownloadCsv}
            disabled={completedCount === 0}
            title="Export Excel-compatible CSV audit log with metrics"
          >
            <span>📊</span>
            <span>Export Summary CSV</span>
          </button>

          {queue.length > 0 && (
            <button
              type="button"
              className="btn-batch-ghost"
              onClick={onClearQueue}
              title="Clear current batch queue"
            >
              <span>🗑️</span>
              <span>Clear</span>
            </button>
          )}
        </div>
      </div>

      {/* Multi-file Drag & Drop Zone */}
      <section
        className="batch-dropzone"
        onDragOver={handleDragOver}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
        role="button"
        tabIndex={0}
      >
        <input
          ref={fileInputRef}
          type="file"
          multiple
          accept=".pdf,.docx,.doc,.png,.jpg,.jpeg,.tiff,.tif,.bmp,.webp"
          style={{ display: 'none' }}
          onChange={handleFileInputChange}
        />
        <div className="batch-dropzone-content">
          <div className="batch-dropzone-icon">☁️</div>
          <div className="batch-dropzone-text">
            <strong>Drag & Drop Multiple Files (PDF, Word, Images)</strong> or <span className="browse-link">Browse files</span>
          </div>
          <span className="batch-dropzone-hint">
            Supports multi-selection of scanned PDFs, Telugu deeds, and photo documents
          </span>
        </div>
      </section>

      {/* Real-time Queue Card */}
      {queue.length > 0 && (
        <section className="batch-queue-card">
          <div className="batch-queue-header">
            <h3 className="queue-title">Real-time Batch Processing Queue</h3>
            {isProcessingBatch && (
              <span className="queue-live-indicator">
                <span className="pulse-dot"></span>
                Processing queue actively...
              </span>
            )}
          </div>

          {/* Statistics Grid */}
          <div className="batch-metrics-grid">
            <div className="metric-box">
              <span className="metric-label">Total Files</span>
              <span className="metric-val">{totalFiles}</span>
            </div>
            <div className="metric-box completed">
              <span className="metric-label">Completed</span>
              <span className="metric-val">{completedCount}</span>
            </div>
            <div className="metric-box in-progress">
              <span className="metric-label">In Progress</span>
              <span className="metric-val">{inProgressCount}</span>
            </div>
            <div className="metric-box queued">
              <span className="metric-label">Queued</span>
              <span className="metric-val">{queuedCount}</span>
            </div>
            {failedCount > 0 && (
              <div className="metric-box failed">
                <span className="metric-label">Failed</span>
                <span className="metric-val">{failedCount}</span>
              </div>
            )}
          </div>

          {/* Progress Bar */}
          <div className="batch-progress-wrapper">
            <div className="progress-labels">
              <span>{percentComplete}% Overall Completion</span>
              <span>{completedCount} of {totalFiles} Documents Completed</span>
            </div>
            <div className="progress-track">
              <div
                className="progress-fill"
                style={{ width: `${percentComplete}%` }}
              ></div>
            </div>
          </div>

          {/* Queue Table */}
          <div className="batch-table-container">
            <table className="batch-table">
              <thead>
                <tr>
                  <th style={{ width: '35%' }}>Filename</th>
                  <th style={{ width: '10%' }}>Format</th>
                  <th style={{ width: '12%' }}>Size</th>
                  <th style={{ width: '18%' }}>Status</th>
                  <th style={{ width: '25%', textAlign: 'right' }}>Actions</th>
                </tr>
              </thead>
              <tbody>
                {queue.map((item) => (
                  <tr key={item.id} className={`queue-row ${item.status}`}>
                    <td className="col-filename">
                      <span className="file-glyph">
                        {item.name.endsWith('.pdf') ? '📄' : item.name.includes('.doc') ? '📝' : '🖼️'}
                      </span>
                      <div className="filename-wrapper">
                        <span className="file-name-text" title={item.name}>{item.name}</span>
                        {item.errorMsg && (
                          <span className="row-error-hint">{item.errorMsg}</span>
                        )}
                      </div>
                    </td>

                    <td>
                      <span className={`type-tag ${getExtClass(item.name)}`}>
                        {getExtBadge(item.name)}
                      </span>
                    </td>

                    <td className="col-size">{formatSize(item.size)}</td>

                    <td>
                      {item.status === 'completed' && (
                        <span className="status-badge badge-success">
                          <span>✓</span> Completed
                        </span>
                      )}
                      {item.status === 'processing' && (
                        <span className="status-badge badge-processing">
                          <span className="spinner-inline"></span> Processing...
                        </span>
                      )}
                      {item.status === 'queued' && (
                        <span className="status-badge badge-queued">
                          <span>⏳</span> In Queue
                        </span>
                      )}
                      {item.status === 'error' && (
                        <span className="status-badge badge-error">
                          <span>✕</span> Failed
                        </span>
                      )}
                    </td>

                    <td className="col-actions">
                      {item.status === 'completed' && (
                        <>
                          <button
                            type="button"
                            className="btn-table-action view"
                            onClick={() => onViewItem(item)}
                            title="View in Dual-Pane Studio"
                          >
                            👁️ View
                          </button>
                          <button
                            type="button"
                            className="btn-table-action pdf-te"
                            onClick={() => onDownloadItemSourcePdf(item)}
                            title="Download Standalone Telugu Source Document as PDF (.pdf)"
                          >
                            📄 Telugu PDF
                          </button>
                          <button
                            type="button"
                            className="btn-table-action pdf-en"
                            onClick={() => onDownloadItemTargetPdf(item)}
                            title="Download Standalone English Translation as PDF (.pdf)"
                          >
                            📄 English PDF
                          </button>
                        </>
                      )}
                      {(item.status === 'error' || item.status === 'completed') && (
                        <button
                          type="button"
                          className="btn-table-action retry"
                          onClick={() => onRetryItem(item.id)}
                          title="Re-process this file"
                        >
                          🔄 Re-process
                        </button>
                      )}
                      {item.status !== 'processing' && (
                        <button
                          type="button"
                          className="btn-table-action remove"
                          onClick={() => onRemoveItem(item.id)}
                          title="Remove from queue"
                        >
                          ✕ Cancel
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </div>
  );
}
