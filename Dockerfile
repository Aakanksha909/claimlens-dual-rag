FROM python:3.13-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN useradd --create-home app && mkdir -p /app/runtime && chown -R app:app /app/runtime
USER app
EXPOSE 8000
# Local development container only; do not expose this demo publicly.
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000", "--noreload"]
