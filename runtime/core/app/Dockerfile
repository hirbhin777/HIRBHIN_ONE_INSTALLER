FROM python:3.12-slim
WORKDIR /app
COPY runtime/core/app/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt
COPY runtime/core/app/main.py /app/main.py
COPY runtime/core/app/static /app/static
COPY core /app/core
EXPOSE 8010
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8010"]
