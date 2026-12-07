FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    iproute2 \
    curl \
    nftables && \
    rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY app.py api_auth.py ./

EXPOSE 5000

RUN useradd -m -s /bin/bash appuser

COPY nftables.conf /etc/nftables.conf

COPY entrypoint.sh /usr/local/bin/entrypoint.sh

RUN chmod 755 /usr/local/bin/entrypoint.sh

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]

CMD ["runuser", "-u", "appuser", "--", "gunicorn", \
     "--bind", "0.0.0.0:5000", \
     "--workers", "2", \
     "--access-logfile", "/var/log/ais/access.log", \
     "--error-logfile", "/var/log/ais/error.log", \
     "--log-level", "info", \
     "app:app"]
