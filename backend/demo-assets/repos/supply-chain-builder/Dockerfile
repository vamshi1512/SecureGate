FROM python:3.11-slim
WORKDIR /service
ADD https://downloads.example.com/install.sh /tmp/install.sh
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY service ./service
CMD ["python", "-m", "service.builder"]
