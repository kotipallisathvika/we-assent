import React from 'react';

export default function SentenceCards({ pairs }) {
  if (!pairs || pairs.length === 0) {
    return (
      <p style={{ color: 'var(--text-muted)', textAlign: 'center', padding: '2.5rem' }}>
        No sentence pairs available for this document.
      </p>
    );
  }

  return (
    <div className="sentence-list">
      {pairs.map((pair, idx) => (
        <div key={idx} className="sentence-card">
          <div className="s-telugu">{pair.telugu}</div>
          <div className="s-english">{pair.english}</div>
        </div>
      ))}
    </div>
  );
}
