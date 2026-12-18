FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HOST=0.0.0.0 TUTOR_DATA_DIR=/data
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home --uid 10001 tutor && mkdir /data && chown tutor:tutor /data
COPY --chown=tutor:tutor . .
USER tutor
EXPOSE 8080
CMD ["python","-m","app.web"]
