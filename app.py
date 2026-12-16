import subprocess, tempfile, os, gc
from fastapi import FastAPI
from fastapi.responses import Response, JSONResponse
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

@app.get("/")
def health():
    return {"status": "Permanent Manim worker is ready"}

@app.post("/render")
def render_manim(item: dict):
    gc.collect()
    code = item.get("code", "")
    quality = item.get("quality", "l")
    
    code = code.replace("from manim_slides import Slide", "")
    code = code.replace("(Slide):", "(Scene):")
    code = code.replace("self.next_slide()", "self.wait(0.5)")

    with tempfile.TemporaryDirectory() as tmpdir:
        script_path = os.path.join(tmpdir, "scene.py")
        with open(script_path, "w") as f:
            f.write(code)
        cmd = [
            "manim",
            f"-q{quality}",
            "--disable_caching",
            "--flush_cache",
            "--media_dir", tmpdir,
            script_path,
            "GeneratedScene"
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            return JSONResponse(status_code=400, content={"error": res.stderr})
        for root, _, files in os.walk(os.path.join(tmpdir, "videos")):
            for file in files:
                if file.endswith(".mp4"):
                    with open(os.path.join(root, file), "rb") as vf:
                        video_bytes = vf.read()
                    gc.collect()
                    return Response(
                        content=video_bytes,
                        media_type="video/mp4",
                        headers={"Content-Disposition": 'attachment; filename="manim-animation.mp4"'}
                    )
    return JSONResponse(status_code=500, content={"error": "No video generated"})
