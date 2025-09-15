# Dockerfile for qa-documents service
FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy service code
COPY services/qa_documents/ ./services/qa_documents/

# Create necessary directories
RUN mkdir -p uploads chroma_db

# Set Python path
ENV PYTHONPATH="${PYTHONPATH}:/app"

# Expose port
EXPOSE 8002

# Run the application
CMD ["uvicorn", "services.qa_documents.api:app", "--host", "0.0.0.0", "--port", "8002"]