FROM python:3.12-slim
WORKDIR /app
COPY simulator.py .
ENV PYTHONUNBUFFERED=1
USER 65534:65534
CMD ["python", "simulator.py"]
