FROM python:3.12-slim

WORKDIR /app

RUN useradd -u 10001 -m appuser
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY wsgi.py ./wsgi.py

USER appuser

EXPOSE 2020

# Gunicorn prod run
CMD ["gunicorn", "-b", "0.0.0.0:2020", "-w", "2", "--threads", "4", "--timeout", "30", "wsgi:app"]
