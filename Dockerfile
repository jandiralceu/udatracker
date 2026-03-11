# Use official Python base image
FROM python:3.13-slim

# Prevent Python from writing .pyc files to disk
ENV PYTHONDONTWRITEBYTECODE=1
# Ensure Python output is sent straight to terminal (unbuffered)
ENV PYTHONUNBUFFERED=1

# Set the working directory within the container
WORKDIR /app

# Copy only requirements file first (leverage Docker cache)
COPY backend/requirements.txt /app/backend/

# Install project dependencies
RUN pip install --no-cache-dir -r backend/requirements.txt

# Copy all project code (backend and frontend) to the container
COPY backend/ /app/backend/
COPY frontend/ /app/frontend/

# Expose port 3200 used by Flask
EXPOSE 3200

# Set PYTHONPATH so Python recognizes the 'backend' module
ENV PYTHONPATH=/app

# Command to run the application using Gunicorn (production WSGI server)
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:3200", "backend.app:app"]
