"""Video 045 – ספינות שרבורג, ערב חג המולד 1969 (ארוך, תלת מימד, בוג ובוגי, קול ברירת מחדל של Speko).
Published on the 57th anniversary (24.12.2026). Built from the 3D BOG & BOGI render of videos/ISR01
(yt3d/shots.py + world.py + compose.py + characters/bog-bogi/duo.py, Blender Cycles via `pip install bpy`),
narration already in videos/ISR01/yt3d/vo (8 scenes, facts re-checked 2026-12-24).

usage:
  python3 make_video.py frames   # clean 3D preview stills of shots 1 and 5 -> /home/claude/he045/prev/sN/
  python3 make_video.py cover    # cinematic cover from shot 1 -> videos/045/cover.jpg
  python3 make_video.py render   # Instagram cut: ISR01_duo_yt.mp4 without the YouTube subscribe card -> videos/045.mp4
"""
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.join(HERE, "..")
Y = os.path.join(V, "ISR01", "yt3d"); ROOT = "/home/claude/he045"
sys.path.insert(0, os.path.join(V, "..", "tools"))
CUT = 68.5  # sum(durs.json) = 68.63 s; the YouTube end card starts right after


def cover():
    from PIL import Image
    from anim_lib import cover as cov, cinematic
    bg = Image.open(f"{ROOT}/prev/s1/0011.jpg").convert("RGB").resize((1080, 1920), Image.LANCZOS)
    im = cov(cinematic(bg, light=(600, 1150)), "5 ספינות", "שישראל שילמה עליהן", "ויצאו בלילה מצרפת", series="מבצעים סודיים")
    im.convert("RGB").save(os.path.join(HERE, "cover.jpg"), quality=92)


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "frames":
        for k in (1, 5):
            subprocess.run(["python3.11", "shots.py", "--", str(k), f"{ROOT}/prev", "8", "preview"], cwd=Y, check=True)
    elif what == "cover":
        cover()
    elif what == "render":
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(V, "ISR01_duo_yt.mp4"), "-t", str(CUT),
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "160k", "-af", f"afade=t=out:st={CUT - 0.3}:d=0.3",
                        "-movflags", "+faststart", os.path.join(V, "045.mp4")], check=True)
