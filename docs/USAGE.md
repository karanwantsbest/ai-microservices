# API Usage Guide

This document provides comprehensive usage examples for all AI microservices.

## Base URLs

- **Main API:** http://localhost:8000
- **Text Summarization:** http://localhost:8001
- **Q&A Documents:** http://localhost:8002
- **Learning Path:** http://localhost:8003
- **Frontend:** http://localhost:3001
- **Flowise:** http://localhost:3000

## Authentication

Currently, no authentication is required for the APIs. In production, you should implement proper authentication and authorization.

## Text Summarization Service (Port 8001)

### Health Check
```bash
curl -X GET http://localhost:8001/health
```

**Response:**
```json
{
  "status": "healthy",
  "service": "text-summarization"
}
```

### Summarize Text
```bash
curl -X POST http://localhost:8001/summarize \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Your long text here...",
    "max_length": 150,
    "style": "concise"
  }'
```

**Parameters:**
- `text` (string, required): Text to summarize
- `max_length` (integer, optional): Maximum summary length in words (default: 150)
- `style` (string, optional): Summary style - "concise", "detailed", or "bullet_points" (default: "concise")

**Response:**
```json
{
  "summary": "Generated summary text...",
  "original_length": 500,
  "summary_length": 75,
  "compression_ratio": 0.15
}
```

### Summarize Document
```bash
curl -X POST http://localhost:8001/summarize-document \
  -F "file=@document.pdf" \
  -F "max_length=200" \
  -F "style=detailed"
```

**Parameters:**
- `file` (file, required): Document file (PDF, DOCX, or TXT)
- `max_length` (integer, optional): Maximum summary length in words
- `style` (string, optional): Summary style

**Response:** Same as text summarization

## Q&A Documents Service (Port 8002)

### Health Check
```bash
curl -X GET http://localhost:8002/health
```

### Upload Document
```bash
curl -X POST http://localhost:8002/upload-document \
  -F "file=@document.pdf"
```

**Response:**
```json
{
  "document_id": "uuid-string",
  "filename": "document.pdf",
  "status": "processed",
  "chunk_count": 15,
  "message": "Document uploaded and processed successfully. 15 text chunks created."
}
```

### Ask Question
```bash
curl -X POST http://localhost:8002/ask \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is the main topic of the document?",
    "document_id": "uuid-string",
    "max_results": 3
  }'
```

**Parameters:**
- `question` (string, required): Your question
- `document_id` (string, optional): Specific document ID to search in (if null, searches all documents)
- `max_results` (integer, optional): Maximum number of source chunks to retrieve (default: 3)

**Response:**
```json
{
  "answer": "Generated answer based on document content...",
  "confidence": 0.85,
  "sources": [
    {
      "filename": "document.pdf",
      "chunk_index": 2,
      "score": 0.92,
      "content_preview": "Relevant excerpt from document..."
    }
  ],
  "document_id": "uuid-string"
}
```

### List Documents
```bash
curl -X GET http://localhost:8002/documents
```

**Response:**
```json
{
  "documents": [
    {
      "document_id": "uuid-string",
      "filename": "document.pdf",
      "file_type": ".pdf",
      "upload_timestamp": "1698765432",
      "chunk_count": 15
    }
  ],
  "total_count": 1
}
```

### Delete Document
```bash
curl -X DELETE http://localhost:8002/documents/uuid-string
```

## Learning Path Service (Port 8003)

### Health Check
```bash
curl -X GET http://localhost:8003/health
```

### Generate Learning Path
```bash
curl -X POST http://localhost:8003/suggest-path \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Python Programming",
    "current_level": "beginner",
    "learning_goals": ["Build web applications", "Understand data structures"],
    "time_commitment": "moderate",
    "preferred_formats": ["text", "video", "hands-on"],
    "background_knowledge": ["Basic programming concepts"]
  }'
```

**Parameters:**
- `topic` (string, required): Learning topic
- `current_level` (string, required): "beginner", "intermediate", or "advanced"
- `learning_goals` (array, required): List of learning objectives
- `time_commitment` (string, optional): "light", "moderate", or "intensive"
- `preferred_formats` (array, optional): Learning format preferences
- `background_knowledge` (array, optional): Existing knowledge areas

**Response:**
```json
{
  "path_id": "uuid-string",
  "topic": "Python Programming",
  "total_duration": "8-12 weeks",
  "difficulty_progression": "Beginner → Intermediate → Advanced",
  "steps": [
    {
      "step_number": 1,
      "title": "Python Fundamentals",
      "description": "Learn basic Python syntax and concepts...",
      "estimated_duration": "2-3 weeks",
      "difficulty_level": "beginner",
      "resources": [
        {
          "type": "tutorial",
          "title": "Python.org Official Tutorial"
        }
      ],
      "prerequisites": [],
      "learning_outcomes": ["Understand Python syntax", "Write basic programs"]
    }
  ],
  "additional_resources": [
    {
      "type": "book",
      "title": "Recommended Python books"
    }
  ],
  "assessment_suggestions": [
    "Complete coding exercises",
    "Build practice projects"
  ]
}
```

### Generate Path from JSON Profile
```bash
curl -X POST http://localhost:8003/suggest-path-json \
  -H "Content-Type: application/json" \
  -d '{
    "learning_profile": {
      "topic": "Machine Learning",
      "current_level": "intermediate",
      "learning_goals": ["Build ML models", "Understand algorithms"],
      "time_commitment": "intensive"
    },
    "preferences": {
      "preferred_formats": ["hands-on", "video"]
    }
  }'
```

### Get Supported Topics
```bash
curl -X GET http://localhost:8003/topics
```

**Response:**
```json
{
  "supported_topics": [
    "Python Programming",
    "JavaScript Development",
    "Machine Learning",
    "Data Science",
    "Web Development"
  ],
  "total_count": 5
}
```

### Analyze Knowledge Gap
```bash
curl -X POST http://localhost:8003/analyze-knowledge \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Machine Learning",
    "current_skills": ["Python basics", "Statistics"],
    "target_skills": ["Deep Learning", "Computer Vision", "NLP"]
  }'
```

## Error Handling

All APIs return appropriate HTTP status codes:

- **200**: Success
- **400**: Bad Request (invalid parameters)
- **404**: Not Found (resource doesn't exist)
- **422**: Validation Error (invalid request body)
- **500**: Internal Server Error

Error response format:
```json
{
  "detail": "Error description"
}
```

## Rate Limiting

Currently no rate limiting is implemented. In production, consider implementing rate limiting to prevent abuse.

## File Upload Limits

- Maximum file size: 10MB (configurable via MAX_FILE_SIZE environment variable)
- Supported formats: PDF, DOCX, TXT

## Environment Variables

See `.env.example` for configuration options:

- `LLM_PROVIDER`: AI provider (openrouter, openai, local)
- `LLM_MODEL`: Model name
- `LLM_API_KEY`: API key for the LLM provider
- `FLOWISE_API_URL`: Flowise service URL
- `MAX_FILE_SIZE`: Maximum upload file size in bytes

## Development vs Production

### Development (Mock Mode)
When LLM credentials are not provided, services fall back to mock implementations that return placeholder responses for testing.

### Production
Configure proper LLM credentials and consider:
- Setting up proper authentication
- Implementing rate limiting
- Using a production database instead of SQLite
- Setting up proper logging and monitoring
- Implementing HTTPS

## Examples with cURL

### Complete Workflow Example

1. **Upload a document:**
```bash
curl -X POST http://localhost:8002/upload-document \
  -F "file=@research_paper.pdf"
```

2. **Ask questions about it:**
```bash
curl -X POST http://localhost:8002/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What are the main findings?"}'
```

3. **Summarize the document:**
```bash
curl -X POST http://localhost:8001/summarize-document \
  -F "file=@research_paper.pdf" \
  -F "style=bullet_points"
```

4. **Generate a learning path:**
```bash
curl -X POST http://localhost:8003/suggest-path \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Research Methodology",
    "current_level": "beginner",
    "learning_goals": ["Understand research methods", "Write better papers"]
  }'
```

## Troubleshooting

### Common Issues

1. **Service not responding**: Check if all services are running on correct ports
2. **File upload fails**: Verify file format and size limits
3. **Empty responses**: Check LLM configuration and API keys
4. **CORS errors in frontend**: Ensure backend services are running

### Health Checks

Check all services are healthy:
```bash
curl http://localhost:8000/health  # Main API
curl http://localhost:8001/health  # Text Summarization
curl http://localhost:8002/health  # Q&A Documents
curl http://localhost:8003/health  # Learning Path
```

## Support

For issues and questions:
1. Check the logs of the relevant service
2. Verify environment variable configuration
3. Ensure all dependencies are installed
4. Check that Flowise is running if using real LLM integration