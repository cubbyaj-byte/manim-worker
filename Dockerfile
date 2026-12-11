FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential pkg-config python3-dev \
    ffmpeg libcairo2-dev libpango1.0-dev dvisvgm \
    texlive texlive-latex-extra texlive-fonts-recommended tipa \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir manim fastapi uvicorn

COPY app.py /app/app.py
WORKDIR /app

EXPOSE 10000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "10000"]
