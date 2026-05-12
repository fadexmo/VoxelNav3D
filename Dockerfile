FROM python:3.12-slim

WORKDIR /app
COPY . .

ENV PYTHONPATH=/app/backend
EXPOSE 8000

CMD ["python", "-m", "voxelnav3d", "serve", "--host", "0.0.0.0", "--port", "8000"]

