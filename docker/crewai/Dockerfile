FROM python:3.11-slim
# ARM64 환경 빌드 안정성 확보용
RUN apt-get update && apt-get install -y gcc g++ python3-dev && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir crewai crewai-tools langchain-openai fastapi uvicorn
WORKDIR /app
