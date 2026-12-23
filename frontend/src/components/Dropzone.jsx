import React, { useRef, useState } from 'react';

export default function Dropzone({
  onFileSelected,
  isProcessing,
  progressMessage,
  filePreview,
  onViewImage,
}) {
  const fileInputRef = useRef(null);
  const [isDragOver, setIsDragOver] = useState(false);

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragOver(true);
  };

  const handleDragLeave = () => {
    setIsDragOver(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragOver(false);
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      onFileSelected(e.dataTransfer.files[0]);
    }
  };

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files.length > 0) {
      onFileSelected(e.target.files[0]);
    }
  };

  const isImage = filePreview?.type === 'image';
  const isPdf = filePreview?.type === 'pdf';

  return (
    <>
      <section
        className={`dropzone ${isDragOver ? 'drag-over' : ''} ${filePreview ? 'has-file' : ''}`}
        onClick={() => fileInputRef.current?.click()}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        aria-label="File Upload Dropzone"
      >
        <div className="dropzone-icon">
          {filePreview ? (isImage ? '🖼️' : isPdf ? '📑' : '📄') : '📥'}
        </div>
        <h2 className="dropzone-title">
          {filePreview ? `Active Document: ${filePreview.name}` : 'Click or Drag & Drop Documents Here'}
        </h2>
        <p className="dropzone-desc">
          Supports PDF (Scanned & Digital), Word (.docx), and Images (PNG, JPG, TIFF, WebP)
        </p>
        <input
          ref={fileInputRef}
          type="file"
          className="file-input-hidden"
          accept=".pdf,.docx,.doc,.png,.jpg,.jpeg,.tiff,.webp"
          onChange={handleFileChange}
        />

        {/* If a file or sample is loaded, show View Image CTA directly in Dropzone */}
        {filePreview && (
          <div className="dropzone-active-actions" onClick={(e) => e.stopPropagation()}>
            {(isImage || isPdf) && (
              <button
                type="button"
                className="btn-view-image"
                onClick={onViewImage}
                title={isImage ? 'View Original Uploaded Image' : 'View Original Document'}
              >
                <span>👁️</span>
                <span>{isImage ? 'View Image' : 'View Document'}</span>
              </button>
            )}
            <button
              type="button"
              className="btn-change-file"
              onClick={() => fileInputRef.current?.click()}
              title="Upload another file"
            >
              <span>🔄 Change / Upload Another File</span>
            </button>
          </div>
        )}
      </section>

      {isProcessing && (
        <div className="progress-card">
          <div className="progress-header">
            <span className="progress-text">{progressMessage || 'Processing document...'}</span>
            <div className="spinner"></div>
          </div>
          <div className="progress-bar-bg">
            <div className="progress-bar-fill"></div>
          </div>
        </div>
      )}
    </>
  );
}
