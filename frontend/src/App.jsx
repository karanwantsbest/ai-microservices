import React, { useState } from 'react'
import TextSummarization from './components/TextSummarization'
import QADocuments from './components/QADocuments'
import LearningPath from './components/LearningPath'
import './App.css'

function App() {
  const [activeTab, setActiveTab] = useState('summarization')

  return (
    <div className="app">
      <header className="app-header">
        <h1>AI Microservices Dashboard</h1>
        <p>Text Summarization • Q&A over Documents • Learning Path Suggestions</p>
      </header>

      <nav className="tab-navigation">
        <button 
          className={`tab-button ${activeTab === 'summarization' ? 'active' : ''}`}
          onClick={() => setActiveTab('summarization')}
        >
          Text Summarization
        </button>
        <button 
          className={`tab-button ${activeTab === 'qa' ? 'active' : ''}`}
          onClick={() => setActiveTab('qa')}
        >
          Q&A Documents
        </button>
        <button 
          className={`tab-button ${activeTab === 'learning' ? 'active' : ''}`}
          onClick={() => setActiveTab('learning')}
        >
          Learning Path
        </button>
      </nav>

      <main className="app-main">
        {activeTab === 'summarization' && <TextSummarization />}
        {activeTab === 'qa' && <QADocuments />}
        {activeTab === 'learning' && <LearningPath />}
      </main>

      <footer className="app-footer">
        <p>AI Microservices with Flowise + LangChain</p>
      </footer>
    </div>
  )
}

export default App