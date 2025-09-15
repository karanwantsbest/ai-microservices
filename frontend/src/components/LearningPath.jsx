import React, { useState, useEffect } from 'react'
import axios from 'axios'

const API_BASE_URL = 'http://localhost:8003'

function LearningPath() {
  const [topic, setTopic] = useState('')
  const [currentLevel, setCurrentLevel] = useState('beginner')
  const [learningGoals, setLearningGoals] = useState('')
  const [timeCommitment, setTimeCommitment] = useState('moderate')
  const [preferredFormats, setPreferredFormats] = useState(['text', 'video'])
  const [backgroundKnowledge, setBackgroundKnowledge] = useState('')
  const [result, setResult] = useState(null)
  const [supportedTopics, setSupportedTopics] = useState([])
  const [recentPaths, setRecentPaths] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    loadSupportedTopics()
    loadRecentPaths()
  }, [])

  const loadSupportedTopics = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/topics`)
      setSupportedTopics(response.data.supported_topics)
    } catch (err) {
      console.error('Failed to load supported topics:', err)
    }
  }

  const loadRecentPaths = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/paths`)
      setRecentPaths(response.data.paths)
    } catch (err) {
      console.error('Failed to load recent paths:', err)
    }
  }

  const handleGeneratePath = async (e) => {
    e.preventDefault()
    
    if (!topic.trim()) {
      setError('Please enter a learning topic')
      return
    }

    if (!learningGoals.trim()) {
      setError('Please enter your learning goals')
      return
    }

    setLoading(true)
    setError('')
    setResult(null)

    try {
      const goalsArray = learningGoals.split(',').map(goal => goal.trim()).filter(goal => goal)
      const backgroundArray = backgroundKnowledge.split(',').map(bg => bg.trim()).filter(bg => bg)

      const response = await axios.post(`${API_BASE_URL}/suggest-path`, {
        topic,
        current_level: currentLevel,
        learning_goals: goalsArray,
        time_commitment: timeCommitment,
        preferred_formats: preferredFormats,
        background_knowledge: backgroundArray
      })
      
      setResult(response.data)
      await loadRecentPaths() // Refresh recent paths
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to generate learning path')
    } finally {
      setLoading(false)
    }
  }

  const handleFormatChange = (format) => {
    setPreferredFormats(prev => 
      prev.includes(format) 
        ? prev.filter(f => f !== format)
        : [...prev, format]
    )
  }

  const formatDuration = (duration) => {
    return duration || 'To be determined'
  }

  const formatDifficulty = (difficulty) => {
    const colors = {
      'beginner': '#28a745',
      'intermediate': '#ffc107',
      'advanced': '#dc3545'
    }
    return (
      <span style={{ 
        color: colors[difficulty.toLowerCase()] || '#6c757d',
        fontWeight: 'bold'
      }}>
        {difficulty}
      </span>
    )
  }

  return (
    <div className="service-container">
      <h2 className="service-title">Learning Path Suggestions</h2>
      
      {/* Learning Path Form */}
      <form onSubmit={handleGeneratePath}>
        <div className="form-group">
          <label className="form-label">Learning Topic:</label>
          <input
            type="text"
            className="form-input"
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
            placeholder="e.g., Python Programming, Machine Learning, Web Development"
            list="supported-topics"
          />
          <datalist id="supported-topics">
            {supportedTopics.map((supportedTopic, index) => (
              <option key={index} value={supportedTopic} />
            ))}
          </datalist>
        </div>

        <div className="form-group">
          <label className="form-label">Current Level:</label>
          <select
            className="form-input form-select"
            value={currentLevel}
            onChange={(e) => setCurrentLevel(e.target.value)}
          >
            <option value="beginner">Beginner</option>
            <option value="intermediate">Intermediate</option>
            <option value="advanced">Advanced</option>
          </select>
        </div>

        <div className="form-group">
          <label className="form-label">Learning Goals (comma-separated):</label>
          <textarea
            className="form-input form-textarea"
            value={learningGoals}
            onChange={(e) => setLearningGoals(e.target.value)}
            placeholder="e.g., Build web applications, Understand algorithms, Get certified"
            rows={3}
          />
        </div>

        <div className="form-group">
          <label className="form-label">Time Commitment:</label>
          <select
            className="form-input form-select"
            value={timeCommitment}
            onChange={(e) => setTimeCommitment(e.target.value)}
          >
            <option value="light">Light (1-5 hours/week)</option>
            <option value="moderate">Moderate (5-15 hours/week)</option>
            <option value="intensive">Intensive (15+ hours/week)</option>
          </select>
        </div>

        <div className="form-group">
          <label className="form-label">Preferred Learning Formats:</label>
          <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap', marginTop: '0.5rem' }}>
            {['text', 'video', 'hands-on', 'audio', 'interactive'].map(format => (
              <label key={format} style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <input
                  type="checkbox"
                  checked={preferredFormats.includes(format)}
                  onChange={() => handleFormatChange(format)}
                />
                {format.charAt(0).toUpperCase() + format.slice(1)}
              </label>
            ))}
          </div>
        </div>

        <div className="form-group">
          <label className="form-label">Background Knowledge (optional, comma-separated):</label>
          <textarea
            className="form-input form-textarea"
            value={backgroundKnowledge}
            onChange={(e) => setBackgroundKnowledge(e.target.value)}
            placeholder="e.g., Basic programming, Mathematics, Previous courses"
            rows={2}
          />
        </div>

        <button 
          type="submit" 
          className="submit-button"
          disabled={loading || !topic.trim() || !learningGoals.trim()}
        >
          {loading ? 'Generating Path...' : 'Generate Learning Path'}
        </button>
      </form>

      {/* Error Display */}
      {error && <div className="error">{error}</div>}

      {/* Recent Paths */}
      {recentPaths.length > 0 && !result && (
        <div style={{ marginTop: '2rem' }}>
          <h3>Recent Learning Paths</h3>
          <div style={{ maxHeight: '200px', overflowY: 'auto' }}>
            {recentPaths.map((path) => (
              <div key={path.path_id} style={{ 
                padding: '1rem', 
                border: '1px solid #e0e0e0', 
                borderRadius: '4px',
                marginBottom: '0.5rem'
              }}>
                <strong>{path.topic}</strong>
                <br />
                <small style={{ color: '#666' }}>
                  {path.step_count} steps • {path.total_duration} • Generated: {new Date(path.generated_at).toLocaleDateString()}
                </small>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Results Display */}
      {result && (
        <div className="result-container">
          <h3 className="result-title">Your Personalized Learning Path: {result.topic}</h3>
          
          <div style={{ marginBottom: '2rem', padding: '1rem', background: 'white', borderRadius: '4px' }}>
            <p><strong>Total Duration:</strong> {formatDuration(result.total_duration)}</p>
            <p><strong>Difficulty Progression:</strong> {result.difficulty_progression}</p>
          </div>

          <h4>Learning Steps:</h4>
          {result.steps && result.steps.map((step, index) => (
            <div key={index} className="learning-step">
              <div className="learning-step-title">
                Step {step.step_number}: {step.title}
              </div>
              <div className="learning-step-meta">
                Duration: {formatDuration(step.estimated_duration)} • 
                Difficulty: {formatDifficulty(step.difficulty_level)}
              </div>
              <p style={{ margin: '1rem 0' }}>{step.description}</p>
              
              {step.prerequisites && step.prerequisites.length > 0 && (
                <div style={{ marginBottom: '1rem' }}>
                  <strong>Prerequisites:</strong>
                  <ul style={{ margin: '0.5rem 0', paddingLeft: '1.5rem' }}>
                    {step.prerequisites.map((prereq, i) => (
                      <li key={i}>{prereq}</li>
                    ))}
                  </ul>
                </div>
              )}

              {step.learning_outcomes && step.learning_outcomes.length > 0 && (
                <div style={{ marginBottom: '1rem' }}>
                  <strong>Learning Outcomes:</strong>
                  <ul style={{ margin: '0.5rem 0', paddingLeft: '1.5rem' }}>
                    {step.learning_outcomes.map((outcome, i) => (
                      <li key={i}>{outcome}</li>
                    ))}
                  </ul>
                </div>
              )}

              {step.resources && step.resources.length > 0 && (
                <div>
                  <strong>Resources:</strong>
                  <ul style={{ margin: '0.5rem 0', paddingLeft: '1.5rem' }}>
                    {step.resources.map((resource, i) => (
                      <li key={i}>
                        {resource.type && <em>({resource.type})</em>} {resource.title}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          ))}

          {result.additional_resources && result.additional_resources.length > 0 && (
            <div style={{ marginTop: '2rem' }}>
              <h4>Additional Resources:</h4>
              <ul>
                {result.additional_resources.map((resource, index) => (
                  <li key={index}>
                    <strong>{resource.type}:</strong> {resource.title}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {result.assessment_suggestions && result.assessment_suggestions.length > 0 && (
            <div style={{ marginTop: '2rem' }}>
              <h4>Assessment Suggestions:</h4>
              <ul>
                {result.assessment_suggestions.map((suggestion, index) => (
                  <li key={index}>{suggestion}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default LearningPath