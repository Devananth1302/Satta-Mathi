import axios from 'axios'

const API_BASE_URL = 'http://127.0.0.1:8000'  // ← Hardcode it directly

const api = axios.create({
  baseURL: API_BASE_URL + '/api/v1',
  timeout: 30000
})

export const analyzeQuery = async (query, history = null) => {
  try {
    const response = await api.post('/analyze', {
      query,
      history
    })
    return response.data
  } catch (error) {
    console.error('Error analyzing query:', error)
    throw error
  }
}

export const searchSections = async (query, limit = 3) => {
  try {
    const response = await api.get('/search', {
      params: { query, limit }
    })
    return response.data
  } catch (error) {
    console.error('Error searching sections:', error)
    throw error
  }
}

export const addSection = async (sectionId, content, metadata = null) => {
  try {
    const response = await api.post('/add-section', {
      section_id: sectionId,
      content,
      metadata
    })
    return response.data
  } catch (error) {
    console.error('Error adding section:', error)
    throw error
  }
}

export const getStats = async () => {
  try {
    const response = await api.get('/stats')
    return response.data
  } catch (error) {
    console.error('Error getting stats:', error)
    throw error
  }
}
