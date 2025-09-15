import React, { useState, useEffect } from 'react'
import axios from 'axios'

const API_BASE_URL = 'http://localhost:8002'

function QADocuments() {
  const [file, setFile] = useState(null)
  const [question, setQuestion] = useState('')
  const [documents, setDocuments] = useState([])
  const [selectedDocument, setSelectedDocument] = useState('')
  const [uploadResult, setUploadResult] = useState(null)
  const [qaResult, setQaResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    loadDocuments()
  }, [])

  const loadDocuments = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/documents`)
      setDocuments(response.data.documents)
    } catch (err) {
      console.error('Failed to load documents:', err)
    }
  }

  const handleFileUpload = async (e) => {
    e.preventDefault()
    if (!file) {
      setError('Please select a file to upload')
      return
    }

    setLoading(true)
    setError('')
    setUploadResult(null)

    try {
      const formData = new FormData()
      formData.append('file', file)

      const response = await axios.post(`${API_BASE_URL}/upload-document`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      })
      
      setUploadResult(response.data)
      setFile(null)
      // Reset file input
      const fileInput = document.querySelector('input[type="file"]')
      if (fileInput) fileInput.value = ''
      
      // Reload documents list
      await loadDocuments()
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to upload document')
    } finally {
      setLoading(false)
    }
  }

  const handleAskQuestion = async (e) => {
    e.preventDefault()
    if (!question.trim()) {
      setError('Please enter a question')
      return
    }

    setLoading(true)
    setError('')
    setQaResult(null)

    try {
      const response = await axios.post(`${API_BASE_URL}/ask`, {
        question,
        document_id: selectedDocument || null,
        max_results: 3
      })
      setQaResult(response.data)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to process question')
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

  const deleteDocument = async (documentId) => {
    if (!confirm('Are you sure you want to delete this document?')) {
      return
    }

    try {
      await axios.delete(`${API_BASE_URL}/documents/${documentId}`)
      await loadDocuments()
      if (selectedDocument === documentId) {
        setSelectedDocument('')
      }
    } catch (err) {
      setError('Failed to delete document')
    }
  }

  return (
    <div className="service-container">
      <h2 className="service-title">Q&A over Documents</h2>
      
      {/* File Upload Section */}
      <div style={{ marginBottom: '2rem' }}>
        <h3>Upload Document</h3>
        <form onSubmit={handleFileUpload}>
          <div className="form-group">
            <label className="form-label">Select Document (PDF, DOCX, TXT):</label>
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
            {loading ? 'Uploading...' : 'Upload Document'}
          </button>
        </form>

        {uploadResult && (
          <div className="success">
            Document uploaded successfully! Created {uploadResult.chunk_count} text chunks for processing.
          </div>
        )}
      </div>

      {/* Documents List */}
      {documents.length > 0 && (
        <div style={{ marginBottom: '2rem' }}>
          <h3>Uploaded Documents</h3>
          <div style={{ maxHeight: '200px', overflowY: 'auto', border: '1px solid #e0e0e0', borderRadius: '4px' }}>
            {documents.map((doc) => (
              <div key={doc.document_id} style={{ 
                padding: '1rem', 
                borderBottom: '1px solid #f0f0f0',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center'
              }}>
                <div>
                  <strong>{doc.filename}</strong>
                  <br />
                  <small style={{ color: '#666' }}>
                    {doc.chunk_count} chunks • {doc.file_type}
                  </small>
                </div>
                <button 
                  onClick={() => deleteDocument(doc.document_id)}
                  style={{ 
                    background: '#e53e3e', 
                    color: 'white', 
                    border: 'none', 
                    padding: '0.25rem 0.5rem', 
                    borderRadius: '4px',
                    cursor: 'pointer',
                    fontSize: '0.8rem'
                  }}
                >
                  Delete
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Question Form */}
      <div>
        <h3>Ask Questions</h3>
        <form onSubmit={handleAskQuestion}>
          <div className="form-group">
            <label className="form-label">Search in Document (optional):</label>
            <select
              className="form-input form-select"
              value={selectedDocument}
              onChange={(e) => setSelectedDocument(e.target.value)}
            >
              <option value="">All documents</option>
              {documents.map((doc) => (
                <option key={doc.document_id} value={doc.document_id}>
                  {doc.filename}
                </option>
              ))}
            </select>
          </div>

          <div className="form-group">
            <label className="form-label">Your Question:</label>
            <textarea
              className="form-input form-textarea"
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="Ask a question about your documents..."
              rows={3}
            />
          </div>

          <button 
            type="submit" 
            className="submit-button"
            disabled={loading || !question.trim() || documents.length === 0}
          >
            {loading ? 'Processing...' : 'Ask Question'}
          </button>
        </form>
      </div>

      {/* Error Display */}
      {error && <div className="error">{error}</div>}

      {/* Results Display */}
      {qaResult && (
        <div className="result-container">
          <h3 className="result-title">Answer</h3>
          <div style={{ marginBottom: '1rem' }}>
            <p style={{ lineHeight: '1.6', fontSize: '1.1rem' }}>{qaResult.answer}</p>
            <p style={{ fontSize: '0.9rem', color: '#666' }}>
              <strong>Confidence:</strong> {(qaResult.confidence * 100).toFixed(1)}%
            </p>
          </div>

          {qaResult.sources && qaResult.sources.length > 0 && (
            <div className="sources-list">
              <h4>Sources:</h4>
              {qaResult.sources.map((source, index) => (
                <div key={index} className="source-item">
                  <div className="source-filename">{source.filename}</div>
                  <div className="source-preview">{source.content_preview}</div>
                  <div style={{ fontSize: '0.8rem', color: '#888', marginTop: '0.25rem' }}>
                    Relevance: {(source.score * 100).toFixed(1)}%
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {documents.length === 0 && (
        <div style={{ textAlign: 'center', padding: '2rem', color: '#666' }}>
          Upload some documents first to start asking questions!
        </div>
      )}
    </div>
  )
}

export default QADocuments