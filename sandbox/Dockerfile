#Dockerfile helps your agent live in a “safe box” — it runs alone and can’t break your real system.
# sandbox/Dockerfile

FROM python:3.10-slim

WORKDIR /app

# Copy everything
COPY . /app

# Install dependencies
RUN pip install --upgrade pip && \
    pip install -r requirements.txt

# Create non-root user for safety
RUN useradd -m agentuser
USER agentuser

# Set environment
ENV PYTHONUNBUFFERED=1

# Default run command
CMD ["python", "main.py"]

