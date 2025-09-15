import React, { useState } from 'react'
import axios from 'axios'

const API_BASE_URL = 'http://localhost:8001'

function TextSummarization() {
  const [text, setText] = useState('')
  const [file, setFile] = useState(null)
  const [maxLength, setMaxLength] = useState(150)
  const [style, setStyle] = useState('concise')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleTextSummarization = async (e) => {
    e.preventDefault()
    if (!text.trim()) {
      setError('Please enter some text to summarize')
      return
    }

    setLoading(true)
    setError('')
    setResult(null)

    try {
      const response = await axios.post(`${API_BASE_URL}/summarize`, {
        text,
        max_length: maxLength,
        style
      })
      setResult(response.data)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to summarize text')
    } finally {
      setLoading(false)
    }
  }

  const handleFileSummarization = async (e) => {
    e.preventDefault()
    if (!file) {
      setError('Please select a file to summarize')
      return
    }

    setLoading(true)
    setError('')
    setResult(null)

    try {
      const formData = new FormData()
      formData.append('file', file)
      formData.append('max_length', maxLength)
      formData.append('style', style)

      const response = await axios.post(`${API_BASE_URL}/summarize-document`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      })
      setResult(response.data)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to summarize document')
    } finally {
      setLoading(false)
    }
  }

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0]
    if (selectedFile) {
      const allowedTypes = ['.pdf', '.docx', '.txt']
      const fileExtension = '.' + selectedFile.name.split('.').pop().toLowerCase()
      
      if (!allowedTypes.includes(fileExtension)) {
        setError(`Unsupported file type. Allowed types: ${allowedTypes.join(', ')}`)
        return
      }
      
      setFile(selectedFile)
      setError('')
    }
  }

  return (
    <div className="service-container">
      <h2 className="service-title">Text Summarization</h2>
      
      {/* Text Input Form */}
      <form onSubmit={handleTextSummarization}>
        <div className="form-group">
          <label className="form-label">Text to Summarize:</label>
          <textarea
            className="form-input form-textarea"
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="Enter the text you want to summarize..."
            rows={6}
          />
        </div>

        <div className="form-group">
          <label className="form-label">Max Length (words):</label>
          <input
            type="number"
            className="form-input"
            value={maxLength}
            onChange={(e) => setMaxLength(parseInt(e.target.value))}
            min={50}
            max={500}
          />
        </div>

        <div className="form-group">
          <label className="form-label">Summary Style:</label>
          <select
            className="form-input form-select"
            value={style}
            onChange={(e) => setStyle(e.target.value)}
          >
            <option value="concise">Concise</option>
            <option value="detailed">Detailed</option>
            <option value="bullet_points">Bullet Points</option>
          </select>
        </div>

        <button 
          type="submit" 
          className="submit-button"
          disabled={loading || !text.trim()}
        >
          {loading ? 'Summarizing...' : 'Summarize Text'}
        </button>
      </form>

      {/* File Upload Form */}
      <hr style={{ margin: '2rem 0', border: '1px solid #e0e0e0' }} />
      
      <form onSubmit={handleFileSummarization}>
        <div className="form-group">
          <label className="form-label">Or Upload a Document:</label>
          <input
            type="file"
            className="form-input"
            onChange={handleFileChange}
            accept=".pdf,.docx,.txt"
          />
          {file && <p style={{ marginTop: '0.5rem', color: '#666' }}>Selected: {file.name}</p>}
        </div>

        <button 
          type="submit" 
          className="submit-button"
          disabled={loading || !file}
        >
          {loading ? 'Summarizing...' : 'Summarize Document'}
        </button>
      </form>

      {/* Error Display */}
      {error && <div className="error">{error}</div>}

      {/* Results Display */}
      {result && (
        <div className="result-container">
          <h3 className="result-title">Summary Result</h3>
          <div style={{ marginBottom: '1rem' }}>
            <strong>Summary:</strong>
            <p style={{ marginTop: '0.5rem', lineHeight: '1.6' }}>{result.summary}</p>
          </div>
          <div style={{ fontSize: '0.9rem', color: '#666' }}>
            <p><strong>Original Length:</strong> {result.original_length} words</p>
            <p><strong>Summary Length:</strong> {result.summary_length} words</p>
            <p><strong>Compression Ratio:</strong> {(result.compression_ratio * 100).toFixed(1)}%</p>
          </div>
        </div>
      )}
    </div>
  )
}

export default TextSummarization