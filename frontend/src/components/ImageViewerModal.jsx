import React, { useEffect, useState } from 'react';

/**
 * ImageViewerModal
 * Lightbox modal to visually inspect uploaded document/image in full resolution
 * with zoom, pan, and rotation controls.
 */
export default function ImageViewerModal({ isOpen, onClose, filePreview }) {
  const [zoom, setZoom] = useState(1);
  const [rotation, setRotation] = useState(0);

  // Reset zoom on open or file change
  useEffect(() => {
    if (isOpen) {
      setZoom(1);
      setRotation(0);
    }
  }, [isOpen, filePreview?.url]);

  // Handle ESC key to close
  useEffect(() => {
    const handleKeyDown = (e) => {
      if (e.key === 'Escape' && isOpen) {
        onClose();
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [isOpen, onClose]);

  if (!isOpen || !filePreview || !filePreview.url) return null;

  const { url, type, name } = filePreview;
  const isImage = type === 'image';
  const isPdf = type === 'pdf';

  const handleZoomIn = (e) => {
    e.stopPropagation();
    setZoom((prev) => Math.min(prev + 0.25, 3.5));
  };

  const handleZoomOut = (e) => {
    e.stopPropagation();
    setZoom((prev) => Math.max(prev - 0.25, 0.4));
  };

  const handleResetZoom = (e) => {
    e.stopPropagation();
    setZoom(1);
    setRotation(0);
  };

  const handleRotate = (e) => {
    e.stopPropagation();
    setRotation((prev) => (prev + 90) % 360);
  };

  return (
    <div className="modal-backdrop" onClick={onClose} role="dialog" aria-modal="true">
      <div className="viewer-modal-dialog" onClick={(e) => e.stopPropagation()}>
        {/* Modal Header */}
        <div className="viewer-modal-header">
          <div className="viewer-modal-title-group">
            <span className={`doc-type-badge ${type}`}>
              {isImage ? '🖼️ IMAGE' : isPdf ? '📑 PDF' : '📄 DOCUMENT'}
            </span>
            <h3 className="viewer-modal-filename" title={name}>
              {name}
            </h3>
          </div>

          <div className="viewer-modal-controls">
            {isImage && (
              <>
                <button
                  type="button"
                  className="modal-ctrl-btn"
                  onClick={handleZoomOut}
                  title="Zoom Out (-)"
                >
                  <span>🔍−</span>
                </button>
                <button
                  type="button"
                  className="modal-ctrl-btn"
                  onClick={handleResetZoom}
                  title="Reset 100%"
                >
                  <span>{Math.round(zoom * 100)}%</span>
                </button>
                <button
                  type="button"
                  className="modal-ctrl-btn"
                  onClick={handleZoomIn}
                  title="Zoom In (+)"
                >
                  <span>🔍+</span>
                </button>
                <button
                  type="button"
                  className="modal-ctrl-btn"
                  onClick={handleRotate}
                  title="Rotate 90° Clockwise"
                >
                  <span>⟳ Rotate</span>
                </button>
              </>
            )}

            <a
              href={url}
              target="_blank"
              rel="noopener noreferrer"
              className="modal-ctrl-btn link-btn"
              title="Open raw file in browser tab"
            >
              <span>↗ New Tab</span>
            </a>

            <button
              type="button"
              className="modal-ctrl-btn close-btn"
              onClick={onClose}
              title="Close Viewer (Esc)"
            >
              <span>✕ Close</span>
            </button>
          </div>
        </div>

        {/* Modal Body */}
        <div className="viewer-modal-body">
          {isImage && (
            <div className="modal-image-scroller">
              <div
                className="modal-image-wrapper"
                style={{
                  transform: `scale(${zoom}) rotate(${rotation}deg)`,
                  transformOrigin: 'top center',
                  transition: 'transform 0.15s ease-out',
                }}
              >
                <img
                  src={url}
                  alt={name}
                  className="modal-doc-image"
                  loading="eager"
                />
              </div>
            </div>
          )}

          {isPdf && (
            <div className="modal-pdf-container">
              <iframe
                src={url}
                title={`Document: ${name}`}
                className="modal-doc-iframe"
              />
            </div>
          )}

          {!isImage && !isPdf && (
            <div className="modal-docx-fallback">
              <span className="docx-icon">📝</span>
              <h4>{name}</h4>
              <p>
                Word (.docx) files cannot be rendered directly as images. You can view the extracted Telugu text and translation in the main studio editor.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
