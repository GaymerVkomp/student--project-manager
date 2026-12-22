FROM python:3.12-slim
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app app
RUN mkdir -p /data && chown 10001:10001 /data
ENV DATA_DIR=/data
USER 10001:10001
VOLUME ["/data"]
EXPOSE 5000
CMD ["python", "-m", "flask", "--app", "app.main:create_app", "run", "--host=0.0.0.0"]
