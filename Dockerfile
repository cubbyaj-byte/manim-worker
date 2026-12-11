FROM python:3.11-slim

RUN apt-get update && apt-get install -y \
    ffmpeg libcairo2-dev libpango1.0-dev \
    texlive texlive-latex-extra texlive-fonts-recommended tipa \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir manim manim-slides fastapi uvicorn

COPY app.py /app/app.py
WORKDIR /app

EXPOSE 10000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "10000"]
