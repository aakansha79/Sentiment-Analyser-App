# Python base image
FROM python:3.11-slim

# Container ke andar working folder
WORKDIR /app

# Pehle dependencies copy
COPY requirements.txt .

# Libraries install
RUN pip install --no-cache-dir -r requirements.txt

# Baaki sab files copy (app.py, test.csv)
COPY . .

# Flask port (info purpose)
EXPOSE 10000

# App start command
CMD ["python", "app.py"]
