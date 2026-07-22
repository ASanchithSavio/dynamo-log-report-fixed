FROM python:3.13-slim-bookworm@sha256:1245b6c39d0b8e49e911c7d07b60cd9ed26016b0e439b6903d5e08730e417553

WORKDIR /app

# Install pinned verifier test dependencies at build time
RUN pip install --no-cache-dir pytest==8.3.4 pytest-json-ctrf==0.3.5

# Copy dataset into environment (no solution files copied)
COPY access.log /app/access.log