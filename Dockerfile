FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY mcp-servers/protocol_rag/requirements.txt /app/protocol_rag_requirements.txt
COPY mcp-servers/patient_sim/requirements.txt /app/patient_sim_requirements.txt
COPY mcp-servers/safety_ops/requirements.txt /app/safety_ops_requirements.txt
COPY backend/requirements.txt /app/backend_requirements.txt

# Install Python dependencies
RUN pip install --no-cache-dir -r /app/protocol_rag_requirements.txt && \
    pip install --no-cache-dir -r /app/patient_sim_requirements.txt && \
    pip install --no-cache-dir -r /app/safety_ops_requirements.txt && \
    pip install --no-cache-dir -r /app/backend_requirements.txt

# Copy application code
COPY . /app

# Expose Gradio port
EXPOSE 7860

# Run Gradio app
CMD ["python", "backend/gradio_app.py"]
