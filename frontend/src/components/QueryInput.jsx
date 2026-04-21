import React, { useState } from 'react'
import '../styles/components.css'

function QueryInput({ onAnalyze, loading }) {
  const [query, setQuery] = useState('')

  const handleSubmit = (e) => {
    e.preventDefault()
    if (query.trim()) {
      onAnalyze(query)
      setQuery('')
    }
  }

  return (
    <div className="query-input-container">
      <form onSubmit={handleSubmit} className="query-form">
        <div className="input-group">
          <textarea
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Ask a legal question about Indian law..."
            className="query-textarea"
            disabled={loading}
            rows="4"
          />
        </div>
        <button
          type="submit"
          disabled={loading || !query.trim()}
          className="analyze-button"
        >
          {loading ? '⏳ Analyzing...' : '⚡ Analyze'}
        </button>
      </form>
    </div>
  )
}

export default QueryInput
