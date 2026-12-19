FROM python:3.12-slim
WORKDIR /srv
COPY app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ .
RUN useradd -m appuser
USER appuser
EXPOSE 5000
CMD gunicorn -b 0.0.0.0:${PORT:-5000} -w 2 app:app
