import React from 'react';

export default function SampleBar({ samples, onSelectSample, isProcessing }) {
  if (!samples || samples.length === 0) return null;

  return (
    <section className="samples-bar" aria-label="Demo Samples">
      <span className="samples-label">⚡ Quick Demos:</span>
      <div className="sample-pills">
        {samples.map((sample) => {
          const isLegal = sample.category === 'Legal Agreement';
          return (
            <button
              key={sample.filename}
              type="button"
              className={`sample-btn ${isLegal ? 'legal' : ''}`}
              title={sample.description}
              disabled={isProcessing}
              onClick={() => onSelectSample(sample.filename)}
            >
              <span>{isLegal ? '⚖️' : '📄'}</span>
              <span>{sample.filename}</span>
            </button>
          );
        })}
      </div>
    </section>
  );
}
