import { useState, useEffect, useCallback } from 'react';
import { api } from '../services/api';

/**
 * Custom hook managing the batch queue state, automatic queue worker,
 * and batch-level manipulations.
 */
export function useBatchQueue({ autoTranslate, documentMode, showToast }) {
  const [batchQueue, setBatchQueue] = useState([]);
  const [isProcessingBatch, setIsProcessingBatch] = useState(false);

  const addBatchFiles = useCallback(
    (newFiles) => {
      if (!newFiles || newFiles.length === 0) return;
      const newItems = newFiles.map((file) => ({
        id: `${file.name}-${Date.now()}-${Math.random()}`,
        file,
        name: file.name,
        size: file.size,
        status: 'queued',
        result: null,
        errorMsg: null,
        processingTime: null,
        pages: 1,
        sourceText: '',
        translatedText: '',
      }));
      setBatchQueue((prev) => [...prev, ...newItems]);
      showToast(`Added ${newItems.length} document(s) to batch queue`, 'info');
    },
    [showToast]
  );

  const clearBatchQueue = useCallback(() => {
    setBatchQueue([]);
    showToast('Batch queue cleared', 'info');
  }, [showToast]);

  const removeBatchItem = useCallback((id) => {
    setBatchQueue((prev) => prev.filter((it) => it.id !== id));
  }, []);

  const retryBatchItem = useCallback(
    (id) => {
      setBatchQueue((prev) =>
        prev.map((it) => (it.id === id ? { ...it, status: 'queued', errorMsg: null } : it))
      );
      showToast('File re-queued for processing', 'info');
    },
    [showToast]
  );

  // Background queue processing worker
  useEffect(() => {
    if (isProcessingBatch) return;

    const nextIndex = batchQueue.findIndex((item) => item.status === 'queued');
    if (nextIndex === -1) return;

    const targetItem = batchQueue[nextIndex];

    async function processQueueItem() {
      setIsProcessingBatch(true);
      setBatchQueue((prev) =>
        prev.map((it, idx) => (idx === nextIndex ? { ...it, status: 'processing' } : it))
      );

      try {
        const start = Date.now();
        const res = await api.processDocument(targetItem.file, {
          translateToEnglish: autoTranslate,
          documentMode,
        });
        const elapsed = ((Date.now() - start) / 1000).toFixed(1);

        setBatchQueue((prev) =>
          prev.map((it, idx) =>
            idx === nextIndex
              ? {
                  ...it,
                  status: 'completed',
                  result: res,
                  processingTime: elapsed,
                  pages: res.total_pages || 1,
                  sourceText: res.full_text || '',
                  translatedText: res.translation?.translated_text || '',
                  errorMsg: null,
                }
              : it
          )
        );
        showToast(`✓ Completed '${targetItem.name}' in ${elapsed}s`, 'success');
      } catch (err) {
        setBatchQueue((prev) =>
          prev.map((it, idx) =>
            idx === nextIndex
              ? {
                  ...it,
                  status: 'error',
                  errorMsg: err.message || 'Processing failed',
                }
              : it
          )
        );
        showToast(`✕ Failed '${targetItem.name}': ${err.message}`, 'error');
      } finally {
        setIsProcessingBatch(false);
      }
    }

    processQueueItem();
  }, [batchQueue, isProcessingBatch, autoTranslate, documentMode, showToast]);

  return {
    batchQueue,
    setBatchQueue,
    isProcessingBatch,
    addBatchFiles,
    clearBatchQueue,
    removeBatchItem,
    retryBatchItem,
  };
}
