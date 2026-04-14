# Use an official lightweight Python image
FROM python:3.11-slim

# Set environment variables
ENV PYTHONUNBUFFERED=True
ENV PORT=8080

# Set working directory
WORKDIR /app

# Install system dependencies (needed for some python packages like textblob)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download required NLTK data for TextBlob
RUN python -m textblob.download_corpora

# Copy local code to the container
COPY . .

# Run the web service on container startup
# Using gunicorn for production
CMD exec gunicorn --bind :$PORT --workers 1 --threads 8 --timeout 0 "app:create_app()"
