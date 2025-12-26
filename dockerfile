FROM python:3.9-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*


COPY requirements-cloud.txt .
RUN pip install --no-cache-dir -r requirements-cloud.txt

COPY cloud_app.py .
COPY .dockerignore .

EXPOSE 8501

CMD ["streamlit", "run", "cloud_app.py", "--server.address=0.0.0.0"]