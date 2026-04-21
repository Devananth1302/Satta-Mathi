import React, { useState } from 'react'
import QueryInput from './components/QueryInput'
import IRACDisplay from './components/IRACDisplay'
import SearchResults from './components/SearchResults'
import { analyzeQuery } from './services/api'
import './styles/App.css'

function App() {
  const [query, setQuery] = useState('')
  const [iracResult, setIracResult] = useState(null)
  const [searchResults, setSearchResults] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const handleAnalyze = async (q) => {
    setLoading(true)
    setError(null)
    
    try {
      const result = await analyzeQuery(q)
      if (result.success) {
        setQuery(q)
        setIracResult(result.irac)
        setSearchResults(result.search_results || [])
      } else {
        setError(result.error || 'Error analyzing query')
      }
    } catch (err) {
      setError(err.message || 'An error occurred')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app">
      <header className="header">
        <div className="header-content">
          <h1>⚖️ SATTAMATHI</h1>
          <p>Legal AI Assistant Powered by GROQ</p>
        </div>
      </header>

      <main className="main">
        <div className="container">
          <QueryInput onAnalyze={handleAnalyze} loading={loading} />
          
          {error && (
            <div className="error-message">
              ❌ {error}
            </div>
          )}

          {iracResult && (
            <>
              <IRACDisplay irac={iracResult} />
              {searchResults.length > 0 && (
                <SearchResults results={searchResults} />
              )}
            </>
          )}

          {loading && (
            <div className="loading">
              <div className="spinner"></div>
              <p>Analyzing legal query...</p>
            </div>
          )}

          {!iracResult && !loading && (
            <div className="welcome">
              <div className="welcome-box">
                <h2>Welcome to SATTAMATHI</h2>
                <p>Ask any legal question related to Indian law</p>
                <ul>
                  <li>✓ What is theft under BNS?</li>
                  <li>✓ What happens if someone assaults me?</li>
                  <li>✓ What are the penalties for defamation?</li>
                </ul>
              </div>
            </div>
          )}
        </div>
      </main>

      <footer className="footer">
        <p>SATTAMATHI © 2024 | Powered by GROQ + ChromaDB</p>
      </footer>
    </div>
  )
}

export default App
