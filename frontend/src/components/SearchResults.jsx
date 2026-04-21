import React from 'react'
import '../styles/components.css'

function SearchResults({ results }) {
  return (
    <div className="search-results-container">
      <h2>📚 Relevant Law Sections</h2>
      <div className="search-results">
        {results.map((result, idx) => (
          <div key={idx} className="search-result">
            <div className="result-header">
              <h3>{result.section_id}</h3>
              <span className="relevance-score">
                {(result.relevance_score * 100).toFixed(0)}% match
              </span>
            </div>
            <p className="result-content">{result.content}</p>
            {result.metadata && result.metadata.title && (
              <p className="result-title">{result.metadata.title}</p>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}

export default SearchResults
