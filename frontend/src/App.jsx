import React, { useEffect, useState } from 'react';
import ActionToolbar from './components/ActionToolbar';
import BatchStudio from './components/BatchStudio';
import Controls from './components/Controls';
import Dropzone from './components/Dropzone';
import DualPaneStudio from './components/DualPaneStudio';
import ImageViewerModal from './components/ImageViewerModal';
import Navbar from './components/Navbar';
import SampleBar from './components/SampleBar';
import Toast from './components/Toast';
import { useToast } from './hooks/useToast';
import { useBatchQueue } from './hooks/useBatchQueue';
import { api } from './services/api';
import { getFileType } from './utils/fileHelpers';
import {
  exportBatchCsv,
  exportBatchZip,
  exportExecutiveDocx,
  exportExecutivePdf,
  exportMetadataJson,
  exportSingleSourcePdf,
  exportSingleTargetPdf,
  exportStampedDocx,
  exportStampedPdf,
} from './utils/exportHelpers';

export default function App() {
  const [activeView, setActiveView] = useState('single'); // 'single' | 'batch'
  const [samples, setSamples] = useState([]);
  const [documentMode, setDocumentMode] = useState('sarvam');
  const [autoTranslate, setAutoTranslate] = useState(true);

  // Single Studio State
  const [isProcessing, setIsProcessing] = useState(false);
  const [isTranslating, setIsTranslating] = useState(false);
  const [progressMessage, setProgressMessage] = useState('');
  const [result, setResult] = useState(null);
  const [sourceText, setSourceText] = useState('');
  const [targetText, setTargetText] = useState('');
  const [filePreview, setFilePreview] = useState(null);
  const [isViewerOpen, setIsViewerOpen] = useState(false);

  // Custom Hooks
  const { toasts, showToast } = useToast();
  const {
    batchQueue,
    isProcessingBatch,
    addBatchFiles,
    clearBatchQueue,
    removeBatchItem,
    retryBatchItem,
  } = useBatchQueue({ autoTranslate, documentMode, showToast });

  // Initial Load: Health check & available samples
  useEffect(() => {
    async function loadInitialData() {
      try {
        const h = await api.getHealth();
        if (h?.sarvam_configured) {
          setDocumentMode('sarvam');
        }
      } catch (err) {
        console.warn('Backend health check error:', err);
        showToast('Backend offline or unreachable', 'error');
      }

      try {
        const s = await api.getSamples();
        setSamples(s);
      } catch (err) {
        console.warn('Failed to load samples:', err);
      }
    }
    loadInitialData();
  }, [showToast]);

  // Update Result State Helper
  const applyResult = (res) => {
    setResult(res);
    setSourceText(res.full_text || '');
    const translation = res.translation || {};
    setTargetText(translation.translated_text || '');
  };

  // Sample Selection Handler
  const handleSelectSample = async (filename) => {
    if (isProcessing) return;
    setIsProcessing(true);
    setProgressMessage(`Processing sample '${filename}'...`);

    try {
      const pType = getFileType(filename);
      setFilePreview({
        url: `/api/samples/${encodeURIComponent(filename)}/raw`,
        type: pType,
        name: filename,
      });
      const res = await api.processSample(filename, {
        translateToEnglish: autoTranslate,
        documentMode,
      });
      applyResult(res);
      showToast(`Sample '${filename}' loaded & processed successfully!`, 'success');
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setIsProcessing(false);
      setProgressMessage('');
    }
  };

  // File Upload Handler
  const handleFileUpload = async (file) => {
    if (isProcessing) return;
    setIsProcessing(true);
    setProgressMessage(`Uploading & processing '${file.name}'...`);

    try {
      const pType = getFileType(file.name, file.type || '');
      setFilePreview({
        url: URL.createObjectURL(file),
        type: pType,
        name: file.name,
      });
      const res = await api.processDocument(file, {
        translateToEnglish: autoTranslate,
        documentMode,
      });
      applyResult(res);
      showToast(`'${file.name}' processed successfully!`, 'success');
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setIsProcessing(false);
      setProgressMessage('');
    }
  };

  // Source Text Change: Clears stale translation when Telugu source is edited
  const handleSourceTextChange = (newText) => {
    setSourceText(newText);
    if (targetText) {
      setTargetText('');
    }
    setResult((prev) => (prev ? { ...prev, translation: null } : prev));
  };

  // Translate Latest Edited Text Handler
  const handleTranslate = async () => {
    if (!sourceText.trim()) {
      showToast('No Telugu text to translate', 'info');
      return;
    }
    if (isTranslating) return;

    // Normalizes inner paragraph line breaks while preserving paragraph boundaries
    const normalizedInput = sourceText
      .split(/\n\s*\n/)
      .map((para) =>
        para
          .split('\n')
          .map((line) => line.trim())
          .filter(Boolean)
          .join(' ')
          .replace(/[ \t]+/g, ' ')
          .trim()
      )
      .filter(Boolean)
      .join('\n\n');

    setIsTranslating(true);
    showToast('Translating latest Telugu text to English...', 'info');

    try {
      const transRes = await api.translateText(normalizedInput, {
        method: documentMode === 'sarvam' ? 'sarvam' : 'auto',
      });
      const translatedStr = transRes.translated_text || '';
      setTargetText(translatedStr);
      setResult((prev) =>
        prev
          ? {
              ...prev,
              full_text: normalizedInput,
              translation: {
                ...prev.translation,
                translated_text: translatedStr,
                raw_translated_text: transRes.raw_translated_text || translatedStr,
                line_pairs: transRes.line_pairs || [],
                engine_used: transRes.engine_used || (documentMode === 'sarvam' ? 'Sarvam AI' : 'Neural MT'),
              },
              unclear_words: transRes.unclear_words || prev.unclear_words || [],
            }
          : {
              file_name: 'Custom Document',
              full_text: normalizedInput,
              translation: {
                translated_text: translatedStr,
                line_pairs: transRes.line_pairs || [],
                engine_used: transRes.engine_used || (documentMode === 'sarvam' ? 'Sarvam AI' : 'Neural MT'),
              },
              unclear_words: transRes.unclear_words || [],
            }
      );
      showToast('Translation updated successfully!', 'success');
    } catch (err) {
      showToast(`Translation failed: ${err.message}`, 'error');
    } finally {
      setIsTranslating(false);
    }
  };

  // Clipboard Helpers
  const handleCopySource = () => {
    if (!sourceText) return;
    navigator.clipboard.writeText(sourceText);
    showToast('Telugu source text copied!', 'success');
  };

  const handleCopyTarget = () => {
    if (!targetText) return;
    navigator.clipboard.writeText(targetText);
    showToast('English translation copied!', 'success');
  };

  // Plain Text Download Helpers
  const handleDownloadSourceTxt = () => {
    downloadBlob(sourceText, `${result?.file_name || 'document'}_extracted.txt`);
    showToast('Source text downloaded as .txt', 'info');
  };

  const handleDownloadTargetTxt = () => {
    downloadBlob(targetText, `${result?.file_name || 'document'}_english.txt`);
    showToast('English translation downloaded as .txt', 'info');
  };

  // Reset Studio Handler
  const handleClear = () => {
    setResult(null);
    setSourceText('');
    setTargetText('');
    setFilePreview(null);
    showToast('Studio cleared', 'info');
  };

  // View Batch Item in Single Studio
  const handleViewBatchItem = (item) => {
    if (item.result) {
      applyResult(item.result);
      if (item.file) {
        const pType = getFileType(item.name, item.file.type || '');
        setFilePreview({
          url: URL.createObjectURL(item.file),
          type: pType,
          name: item.name,
        });
      }
      setActiveView('single');
      showToast(`Loaded '${item.name}' into Dual-Pane Studio`, 'info');
    }
  };

  // Batch Item PDF Downloads
  const handleDownloadBatchItemSourcePdf = async (item) => {
    const text = item.sourceText || item.result?.full_text;
    if (!text) {
      showToast('No Telugu source text available to download', 'info');
      return;
    }
    showToast(`Generating Telugu source PDF for '${item.name}'...`, 'info');
    try {
      await api.downloadSinglePdf(`${item.name.replace(/\.[^/.]+$/, '')}_Telugu_Source`, text, 'te');
      showToast(`Telugu PDF downloaded for '${item.name}'!`, 'success');
    } catch (err) {
      showToast(err.message, 'error');
    }
  };

  const handleDownloadBatchItemTargetPdf = async (item) => {
    const text = item.translatedText || item.result?.translation?.translated_text;
    if (!text) {
      showToast('No English translation available to download', 'info');
      return;
    }
    showToast(`Generating English translation PDF for '${item.name}'...`, 'info');
    try {
      await api.downloadSinglePdf(`${item.name.replace(/\.[^/.]+$/, '')}_English_Translation`, text, 'en');
      showToast(`English translation PDF downloaded for '${item.name}'!`, 'success');
    } catch (err) {
      showToast(err.message, 'error');
    }
  };


  return (
    <>
      <Navbar
        activeView={activeView}
        setActiveView={setActiveView}
        batchCount={batchQueue.length}
      />

      <main className="main-wrapper">
        <Controls
          documentMode={documentMode}
          setDocumentMode={setDocumentMode}
          autoTranslate={autoTranslate}
          setAutoTranslate={setAutoTranslate}
        />

        {activeView === 'single' && (
          <>
            <SampleBar
              samples={samples}
              onSelectSample={handleSelectSample}
              isProcessing={isProcessing}
            />

            <Dropzone
              onFileSelected={handleFileUpload}
              isProcessing={isProcessing}
              progressMessage={progressMessage}
              filePreview={filePreview}
              onViewImage={() => setIsViewerOpen(true)}
            />

            <DualPaneStudio
              result={result}
              sourceText={sourceText}
              setSourceText={handleSourceTextChange}
              targetText={targetText}
              setTargetText={setTargetText}
              onTranslate={handleTranslate}
              isTranslating={isTranslating}
              filePreview={filePreview}
              onViewImage={() => setIsViewerOpen(true)}
              onCopySource={handleCopySource}
              onCopyTarget={handleCopyTarget}
              onDownloadSourceTxt={handleDownloadSourceTxt}
              onDownloadTargetTxt={handleDownloadTargetTxt}
              onDownloadSourcePdf={() => exportSingleSourcePdf(result, sourceText, showToast)}
              onDownloadTargetPdf={() => exportSingleTargetPdf(result, targetText, showToast)}
              onDownloadStampedDocx={() => exportStampedDocx(result, showToast)}
              onDownloadStampedPdf={() => exportStampedPdf(result, showToast)}
            />

            <ActionToolbar
              result={result}
              onDownloadSourcePdf={() => exportSingleSourcePdf(result, sourceText, showToast)}
              onDownloadTargetPdf={() => exportSingleTargetPdf(result, targetText, showToast)}
              onExportCombinedPdf={() => exportExecutivePdf(result, sourceText, showToast)}
              onExportDocx={() => exportExecutiveDocx(result, sourceText, showToast)}
              onExportStampedDocx={() => exportStampedDocx(result, showToast)}
              onExportStampedPdf={() => exportStampedPdf(result, showToast)}
              onExportJson={() => exportMetadataJson(result, showToast)}
              onClear={handleClear}
            />
          </>
        )}

        {activeView === 'batch' && (
          <BatchStudio
            queue={batchQueue}
            onAddFiles={addBatchFiles}
            onClearQueue={clearBatchQueue}
            onRemoveItem={removeBatchItem}
            onRetryItem={retryBatchItem}
            onViewItem={handleViewBatchItem}
            onDownloadZip={() => exportBatchZip(batchQueue, documentMode, showToast)}
            onDownloadCsv={() => exportBatchCsv(batchQueue, documentMode, showToast)}
            onDownloadItemSourcePdf={handleDownloadBatchItemSourcePdf}
            onDownloadItemTargetPdf={handleDownloadBatchItemTargetPdf}
            isProcessingBatch={isProcessingBatch}
          />
        )}

      </main>

      <ImageViewerModal
        isOpen={isViewerOpen}
        onClose={() => setIsViewerOpen(false)}
        filePreview={filePreview}
      />

      <Toast toasts={toasts} />
    </>
  );
}
