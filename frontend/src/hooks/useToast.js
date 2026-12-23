import { useState, useCallback } from 'react';

/**
 * Custom hook for managing UI toast notifications.
 * @param {number} [duration=3800] Timeout in milliseconds before toast disappears.
 * @returns {{ toasts: Array<{ id: number, message: string, type: string }>, showToast: (message: string, type?: string) => void }}
 */
export function useToast(duration = 3800) {
  const [toasts, setToasts] = useState([]);

  const showToast = useCallback(
    (message, type = 'info') => {
      const id = Date.now() + Math.random();
      setToasts((prev) => [...prev, { id, message, type }]);
      setTimeout(() => {
        setToasts((prev) => prev.filter((t) => t.id !== id));
      }, duration);
    },
    [duration]
  );

  return { toasts, showToast };
}
