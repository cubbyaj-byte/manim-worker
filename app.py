import subprocess, tempfile, os, base64, gc, re
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

INTRO_CACHE = {}

INTRO_SCRIPT = """from manim import *
import numpy as np

class GeneratedScene(Scene):
    def construct(self):
        self.camera.background_color = "#09090b"

        ring = Circle(radius=1.15, color=BLUE_C, stroke_width=6)
        orbit_1 = Ellipse(width=3.3, height=1.0, color=TEAL_C, stroke_width=3).rotate(PI / 4)
        orbit_2 = Ellipse(width=3.3, height=1.0, color=PURPLE_C, stroke_width=3).rotate(-PI / 4)
        core_dot = Dot(color=YELLOW_C, radius=0.14)
        logo = VGroup(ring, orbit_1, orbit_2, core_dot).shift(UP * 1.45)

        title = Text("Manim Visual Studio", font_size=46, color=WHITE).next_to(logo, DOWN, buff=0.45)
        subtitle = Text("No-Code 2D & 3D Math & Science Animation", font_size=24, color=GRAY_B).next_to(title, DOWN, buff=0.2)
        creator = Text("Created by Anthony Ray Sisneros", font_size=28, color=YELLOW_C).next_to(subtitle, DOWN, buff=0.35)

        self.play(Create(ring), Create(orbit_1), Create(orbit_2), GrowFromCenter(core_dot), run_time=2.2)
        self.play(Write(title), FadeIn(subtitle, shift=UP * 0.2), run_time=2.0)
        self.play(FadeIn(creator, shift=UP * 0.2), Indicate(core_dot, color=YELLOW_C), run_time=1.8)
        self.wait(4.5)
        self.play(FadeOut(logo), FadeOut(subtitle), FadeOut(creator), title.animate.scale(0.65).to_edge(UP, buff=0.45), run_time=1.5)

        sec2_head = Text("1. Morph Equations & Physics Visually", font_size=30, color=TEAL_C).next_to(title, DOWN, buff=0.35)
        eq_1 = MathTex(r"E_{\\text{total}} = U_g + K", font_size=46, color=WHITE).shift(UP * 0.1)
        eq_2 = MathTex(r"mgh = \\frac{1}{2}mv^2", font_size=48, color=BLUE_C).shift(UP * 0.1)
        eq_3 = MathTex(r"v = \\sqrt{2gh}", font_size=50, color=GREEN_C).shift(UP * 0.1)
        sec2_note = Text("Click & drag shapes — zero Python typing required", font_size=24, color=GRAY_B).to_edge(DOWN, buff=0.85)

        self.play(FadeIn(sec2_head, shift=DOWN * 0.15), Write(eq_1), run_time=2.2)
        self.play(FadeIn(sec2_note), run_time=1.3)
        self.wait(1.5)
        self.play(ReplacementTransform(eq_1, eq_2), run_time=2.0)
        self.wait(1.5)
        self.play(ReplacementTransform(eq_2, eq_3), Circumscribe(eq_3, color=YELLOW_C), run_time=2.0)
        self.wait(1.5)
        self.play(FadeOut(sec2_head), FadeOut(eq_3), FadeOut(sec2_note), run_time=1.0)

        sec3_head = Text("2. Plot Slopes, Curves & Geometry Live", font_size=30, color=PURPLE_C).next_to(title, DOWN, buff=0.35)
        axes = Axes(
            x_range=[-3, 3, 1],
            y_range=[-2, 4, 1],
            x_length=5.5,
            y_length=3.4,
            axis_config={"color": GRAY_B, "include_tip": True}
        ).shift(DOWN * 0.35)
        curve = axes.plot(lambda x: 0.5 * x**2 - 1, color=YELLOW_C, stroke_width=4)
        slope_line = axes.plot(lambda x: x - 1.5, x_range=[-0.5, 2.8], color=RED_C, stroke_width=3)
        dot_pt = Dot(axes.c2p(1, -0.5), color=GREEN_C, radius=0.1)
        slope_lbl = Text("Slope m = 1.0", font_size=22, color=RED_C).next_to(dot_pt, RIGHT, buff=0.25)

        self.play(FadeIn(sec3_head), Create(axes), run_time=2.2)
        self.play(Create(curve), run_time=2.0)
        self.play(GrowFromCenter(dot_pt), Create(slope_line), Write(slope_lbl), run_time=2.3)
        self.wait(3.0)
        self.play(
            FadeOut(sec3_head), FadeOut(axes), FadeOut(curve),
            FadeOut(slope_line), FadeOut(dot_pt), FadeOut(slope_lbl),
            run_time=1.5
        )
        self.wait(2.0)

        box = RoundedRectangle(corner_radius=0.25, width=10.8, height=4.2, color=GOLD_C, fill_opacity=0.08, stroke_width=3).shift(DOWN * 0.3)
        pol_title = Text("Original Studio © 2026 Anthony Ray Sisneros", font_size=32, color=GOLD_C).move_to(box.get_top()).shift(DOWN * 0.65)
        pol_line1 = Text("• Built for students, teachers & visual learners", font_size=24, color=WHITE).next_to(pol_title, DOWN, buff=0.45)
        pol_line2 = Text("• Use responsibly — no cloning or copycatting", font_size=24, color=RED_C).next_to(pol_line1, DOWN, buff=0.3)
        pol_line3 = Text("Complete the quick survey & pledge to enter!", font_size=24, color=TEAL_C).next_to(pol_line2, DOWN, buff=0.4)

        self.play(Create(box), Write(pol_title), run_time=2.0)
        self.play(FadeIn(pol_line1, shift=RIGHT * 0.2), run_time=1.4)
        self.play(FadeIn(pol_line2, shift=RIGHT * 0.2), run_time=1.4)
        self.play(FadeIn(pol_line3, shift=UP * 0.2), run_time=1.4)
        self.wait(4.3)
        self.play(FadeOut(title), FadeOut(box), FadeOut(pol_title), FadeOut(pol_line1), FadeOut(pol_line2), FadeOut(pol_line3), run_time=1.5)
"""

def _compile_manim(code: str, quality: str = "l"):
    gc.collect()
    code = code.replace("from manim_slides import Slide", "")
    code = code.replace("(Slide):", "(Scene):")
    code = code.replace("self.next_slide()", "self.wait(0.5)")

    # Auto-fix single-argument Transform(obj) calls missing a target object
    code = re.sub(
        r"\b(?:ReplacementTransform|Transform|FadeTransform|ClockwiseTransform|CounterclockwiseTransform)\(\s*([A-Za-z0-9_]+)\s*\)",
        r"Indicate(\1)",
        code
    )

    if "import numpy as np" not in code:
        code = "import numpy as np\n" + code

    match = re.search(r"class\s+([A-Za-z0-9_]+)\s*\(\s*(?:ThreeDScene|MovingCameraScene|ZoomedScene|Scene)\s*\)", code)
    scene_name = match.group(1) if match else "GeneratedScene"

    with tempfile.TemporaryDirectory() as tmpdir:
        script_path = os.path.join(tmpdir, "scene.py")
        with open(script_path, "w") as f:
            f.write(code)

        cmd = [
            "manim",
            f"-q{quality}",
            "--disable_caching",
            "--media_dir",
            tmpdir,
            script_path,
            scene_name,
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            return {"error": res.stderr}

        for root, _, files in os.walk(os.path.join(tmpdir, "videos")):
            for file in files:
                if file.endswith(".mp4"):
                    with open(os.path.join(root, file), "rb") as vf:
                        b64 = base64.b64encode(vf.read()).decode("utf-8")
                    gc.collect()
                    return {"video_base64": b64}

    return {"error": "No video generated"}

@app.get("/")
def health():
    return {"status": "Permanent Manim worker is ready"}

@app.get("/intro")
def get_intro(quality: str = "l"):
    if quality in INTRO_CACHE:
        return {"video_base64": INTRO_CACHE[quality]}
    result = _compile_manim(INTRO_SCRIPT, quality)
    if "video_base64" in result:
        INTRO_CACHE[quality] = result["video_base64"]
    return result

@app.post("/render")
def render_manim(item: dict):
    code = item.get("code", "")
    quality = item.get("quality", "l")
    return _compile_manim(code, quality)
