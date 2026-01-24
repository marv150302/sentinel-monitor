# Use Python 3.12 slim image
FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy simulator code
COPY . .

# Run simulators
CMD ["python", "-m", "simulator"]