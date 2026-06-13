# Dockerfile para deploy do CineMetrics Dashboard

# Base limpa do Python
FROM python:3.11-slim

# Configurações do Python para otimizar containers
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    STREAMLIT_SERVER_PORT=8501 \
    STREAMLIT_SERVER_HEADLESS=true \
    STREAMLIT_SERVER_ADDRESS=0.0.0.0

WORKDIR /app

# Instalar utilitários básicos do sistema (necessários para curl healthcheck)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copiar apenas os requisitos primeiro para aproveitar o cache de camadas do Docker
COPY requirements.txt .

# Instalar dependências
RUN pip install --no-cache-dir -r requirements.txt

# Copiar a aplicação, os dados e a configuração do Streamlit
COPY .streamlit/ .streamlit/
COPY app.py .
COPY ["Top 500 Movies Ranked by Combined Critics and Audience Scores.csv", "."]

# Expor a porta do Streamlit
EXPOSE 8501

# Healthcheck do container
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1

# Rodar a aplicação
CMD ["streamlit", "run", "app.py"]