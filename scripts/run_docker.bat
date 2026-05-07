@echo off
docker build -t ai-secops-copilot .
docker run --rm -p 8000:8000 --env-file .env ai-secops-copilot