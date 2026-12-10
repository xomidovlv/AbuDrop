FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY bot/requirements.txt ./bot-requirements.txt
COPY backend/requirements.txt ./backend-requirements.txt
RUN pip install --no-cache-dir -r bot-requirements.txt -r backend-requirements.txt
COPY bot/app ./bot/app
COPY backend/app ./backend/app
CMD ["python", "-m", "bot.app.main"]
