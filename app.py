import subprocess, tempfile, os, base64
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

@app.get("/")
def health():
    return {"status": "Permanent Manim worker is ready"}

@app.post("/render")
def render_manim(item: dict):
    code = item.get("code", "")
    quality = item.get("quality", "l")
    with tempfile.TemporaryDirectory() as tmpdir:
        script_path = os.path.join(tmpdir, "scene.py")
        with open(script_path, "w") as f:
            f.write(code)
        cmd = ["manim", f"-q{quality}", "--media_dir", tmpdir, script_path, "GeneratedScene"]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            return {"error": res.stderr}
        for root, _, files in os.walk(os.path.join(tmpdir, "videos")):
            for file in files:
                if file.endswith(".mp4"):
                    with open(os.path.join(root, file), "rb") as vf:
                        b64 = base64.b64encode(vf.read()).decode("utf-8")
                    return {"video_base64": b64}
    return {"error": "No video generated"}
