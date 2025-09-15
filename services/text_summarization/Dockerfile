# Dockerfile for text-summarization service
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
COPY services/text_summarization/ ./services/text_summarization/

# Create uploads directory
RUN mkdir -p uploads

# Set Python path
ENV PYTHONPATH="${PYTHONPATH}:/app"

# Expose port
EXPOSE 8001

# Run the application
CMD ["uvicorn", "services.text_summarization.api:app", "--host", "0.0.0.0", "--port", "8001"]