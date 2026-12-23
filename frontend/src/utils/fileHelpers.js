/**
 * We Assent - File and Download Utilities
 */

/**
 * Detects general file category based on filename extension and MIME type.
 * @param {string} filename 
 * @param {string} [mimeType=''] 
 * @returns {'image' | 'pdf' | 'docx' | 'other'}
 */
export function getFileType(filename, mimeType = '') {
  const ext = filename?.split('.').pop()?.toLowerCase() || '';
  if (mimeType.startsWith('image/') || ['png', 'jpg', 'jpeg', 'webp', 'tiff', 'bmp'].includes(ext)) {
    return 'image';
  }
  if (mimeType === 'application/pdf' || ext === 'pdf') {
    return 'pdf';
  }
  if (ext === 'docx' || ext === 'doc') {
    return 'docx';
  }
  return 'other';
}

/**
 * Triggers a client-side browser download for raw content or text blobs.
 * @param {string|Blob} content 
 * @param {string} filename 
 * @param {string} [type='text/plain'] 
 */
export function downloadBlob(content, filename, type = 'text/plain') {
  if (!content) return;
  const blob = typeof content === 'string' ? new Blob([content], { type }) : content;
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}
