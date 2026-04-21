import React from 'react'
import '../styles/components.css'

function IRACDisplay({ irac }) {
  const confidenceColor = irac.confidence_score >= 0.8 
    ? '#10b981' 
    : irac.confidence_score >= 0.6 
    ? '#f59e0b' 
    : '#ef4444'

  return (
    <div className="irac-container">
      <div className="irac-box">
        <div className="section issue">
          <h2>📋 Issue</h2>
          <p>{irac.issue || 'Not specified'}</p>
        </div>

        <div className="section rule">
          <h2>⚖️ Rule</h2>
          <p>{irac.rule || 'Not specified'}</p>
        </div>

        <div className="section analysis">
          <h2>🔍 Analysis</h2>
          <p>{irac.analysis || 'Not specified'}</p>
        </div>

        <div className="section conclusion">
          <h2>✅ Conclusion</h2>
          <p>{irac.conclusion || 'Not specified'}</p>
        </div>

        {irac.penalties && (
          <div className="section penalties">
            <h2>⚠️ Penalties</h2>
            <p>{irac.penalties}</p>
          </div>
        )}

        {irac.next_steps && (
          <div className="section next-steps">
            <h2>→ Next Steps</h2>
            <p>{irac.next_steps}</p>
          </div>
        )}

        <div className="confidence-bar">
          <div 
            className="confidence-fill" 
            style={{
              width: `${irac.confidence_score * 100}%`,
              backgroundColor: confidenceColor
            }}
          ></div>
        </div>
        <p className="confidence-text">
          Confidence: {(irac.confidence_score * 100).toFixed(0)}%
        </p>
      </div>
    </div>
  )
}

export default IRACDisplay
