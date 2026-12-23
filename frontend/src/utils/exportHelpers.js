import { api } from '../services/api';
import { downloadBlob } from './fileHelpers';

/**
 * Downloads a bilingual executive PDF report.
 */
export async function exportExecutivePdf(result, sourceText, showToast) {
  if (!result) return;
  showToast('Generating executive Bilingual PDF (.pdf) report...', 'info');
  try {
    await api.downloadExecutivePdf(
      result.file_name || 'document',
      sourceText,
      result,
      result.translation
    );
    showToast('Executive PDF report downloaded!', 'success');
  } catch (err) {
    showToast(err.message, 'error');
  }
}

/**
 * Downloads standalone Telugu source PDF.
 */
export async function exportSingleSourcePdf(result, sourceText, showToast) {
  if (!sourceText) return;
  showToast('Generating Telugu source PDF...', 'info');
  try {
    await api.downloadSinglePdf(
      `${result?.file_name || 'document'}_Telugu_Source`,
      sourceText,
      'te'
    );
    showToast('Telugu source PDF downloaded!', 'success');
  } catch (err) {
    showToast(err.message, 'error');
  }
}

/**
 * Downloads standalone English translation PDF.
 */
export async function exportSingleTargetPdf(result, targetText, showToast) {
  if (!targetText) return;
  showToast('Generating English translation PDF...', 'info');
  try {
    await api.downloadSinglePdf(
      `${result?.file_name || 'document'}_English_Translation`,
      targetText,
      'en'
    );
    showToast('English translation PDF downloaded!', 'success');
  } catch (err) {
    showToast(err.message, 'error');
  }
}

/**
 * Downloads bilingual executive Word DOCX report.
 */
export async function exportExecutiveDocx(result, sourceText, showToast) {
  if (!result) return;
  showToast('Generating executive Word (.docx) report...', 'info');
  try {
    await api.downloadExecutiveDocx(
      result.file_name || 'document',
      sourceText,
      result,
      result.translation
    );
    showToast('Word report downloaded!', 'success');
  } catch (err) {
    showToast(err.message, 'error');
  }
}

/**
 * Exports ₹100 Stamped Word Deed.
 */
export async function exportStampedDocx(result, showToast) {
  if (!result?.legal_analysis) {
    showToast('No legal agreement data available for stamped deed', 'info');
    return;
  }
  showToast('Generating ₹100 Stamped Word deed...', 'info');
  try {
    await api.downloadStampedDocx(result.legal_analysis);
    showToast('Stamped Word deed downloaded!', 'success');
  } catch (err) {
    showToast(err.message, 'error');
  }
}

/**
 * Exports ₹100 Non-Judicial Stamped PDF Deed.
 */
export async function exportStampedPdf(result, showToast) {
  if (!result?.legal_analysis) {
    showToast('No legal agreement data available for stamped PDF', 'info');
    return;
  }
  showToast('Generating ₹100 Non-Judicial Stamped PDF...', 'info');
  try {
    await api.downloadStampedPdf(result.legal_analysis);
    showToast('Stamped PDF downloaded!', 'success');
  } catch (err) {
    showToast(err.message, 'error');
  }
}

/**
 * Downloads JSON metadata for the processed document.
 */
export function exportMetadataJson(result, showToast) {
  if (!result) return;
  downloadBlob(
    JSON.stringify(result, null, 2),
    `${result.file_name || 'document'}_metadata.json`,
    'application/json'
  );
  showToast('Metadata JSON downloaded!', 'info');
}

/**
 * Packages completed batch documents into a ZIP archive.
 */
export async function exportBatchZip(batchQueue, documentMode, showToast) {
  const completed = batchQueue.filter((it) => it.status === 'completed');
  if (completed.length === 0) {
    showToast('No completed documents to download', 'info');
    return;
  }

  showToast('Generating structured ZIP archive with translations & audit report...', 'info');
  try {
    const itemsPayload = completed.map((it) => ({
      filename: it.name,
      source_text: it.sourceText || it.result?.full_text || '',
      translated_text: it.translatedText || it.result?.translation?.translated_text || '',
      status: 'completed',
      processing_time: parseFloat(it.processingTime) || 0.0,
      pages: it.pages || 1,
      engine: documentMode === 'sarvam' ? 'Sarvam Vision 2.1 & Mayura NMT' : 'Offline EasyOCR & MarianMT',
    }));

    await api.downloadBatchZip(itemsPayload, `we_assent_batch_export_${Date.now()}.zip`);
    showToast('Batch ZIP archive downloaded!', 'success');
  } catch (err) {
    showToast(err.message, 'error');
  }
}

/**
 * Exports Excel-compatible CSV audit log for the batch.
 */
export function exportBatchCsv(batchQueue, documentMode, showToast) {
  const completed = batchQueue.filter((it) => it.status === 'completed');
  if (completed.length === 0) {
    showToast('No completed documents to export', 'info');
    return;
  }

  const headers = [
    'Index',
    'Filename',
    'Status',
    'Pages',
    'Processing Time (s)',
    'Source Word Count',
    'Translated Word Count',
    'Engine Mode',
  ];

  const rows = completed.map((it, idx) => [
    idx + 1,
    `"${it.name.replace(/"/g, '""')}"`,
    it.status,
    it.pages || 1,
    it.processingTime || 0,
    (it.sourceText || it.result?.full_text || '').trim().split(/\s+/).filter(Boolean).length,
    (it.translatedText || it.result?.translation?.translated_text || '').trim().split(/\s+/).filter(Boolean).length,
    documentMode === 'sarvam' ? 'Sarvam AI Vision 2.1' : 'Offline EasyOCR + MarianMT',
  ]);

  const csvContent =
    '\uFEFF' + [headers.join(','), ...rows.map((r) => r.join(','))].join('\r\n');
  downloadBlob(csvContent, `we_assent_batch_audit_${Date.now()}.csv`, 'text/csv;charset=utf-8');
  showToast('Batch audit report CSV downloaded!', 'success');
}

/**
 * Exports consolidated multi-document PDF report for the batch.
 */
export async function exportBatchCombinedPdf(batchQueue, documentMode, showToast) {
  const completed = batchQueue.filter((it) => it.status === 'completed');
  if (completed.length === 0) {
    showToast('No completed documents to generate PDF report', 'info');
    return;
  }

  showToast('Compiling executive consolidated batch PDF report...', 'info');
  try {
    const itemsPayload = completed.map((it) => ({
      filename: it.name,
      source_text: it.sourceText || it.result?.full_text || '',
      translated_text: it.translatedText || it.result?.translation?.translated_text || '',
      status: 'completed',
      processing_time: parseFloat(it.processingTime) || 0.0,
      pages: it.pages || 1,
      engine: documentMode === 'sarvam' ? 'Sarvam Vision 2.1 & Mayura NMT' : 'Offline EasyOCR & MarianMT',
    }));

    await api.downloadBatchPdf(
      itemsPayload,
      'We Assent - Batch Document Intelligence Report',
      `we_assent_batch_report_${Date.now()}.pdf`
    );
    showToast('Combined batch PDF report downloaded!', 'success');
  } catch (err) {
    showToast(err.message, 'error');
  }
}
