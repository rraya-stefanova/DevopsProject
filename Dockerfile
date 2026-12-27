FROM python:3.12-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt
COPY src/ src/
COPY k8s/manage_setup.py app.py ./

USER 10001
EXPOSE 5000
CMD [ "gunicorn", "app:app", "--worker-class", "asgi", "--workers", "2", "--bind", "0.0.0.0:5000", "--no-control-socket", "--error-logfile", "-"]