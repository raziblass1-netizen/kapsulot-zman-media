"""Video 042 – מו ברג: שחקן הבייסבול היהודי שנשלח לציריך 1944 לבדוק אם לגרמניה הנאצית יש פצצה (ארוך, תלת מימד, בוג ובוגי, קול ברירת מחדל של Speko).
3D toy-diorama pipeline like videos/041 (+ BOG & BOGI) (yt3d/shots.py + world.py + compose.py, Blender Cycles via `pip install bpy`).

usage:
  python3 prep_audio.py             # vo/parts -> vo/K.wav, segs.json, yt3d/durs.json, yt3d/duo_tl.json
  python3 make_video.py frames        # preview stills of every shot -> /home/claude/he042/prev/sN/
  python3 make_video.py render        # render all shots (10 fps), upscale + interpolate, mix audio, compose -> videos/042.mp4
  python3 make_video.py cover         # cinematic cover -> videos/042/cover.jpg
"""
import os, sys, subprocess, json
HERE = os.path.dirname(os.path.abspath(__file__)); Y = os.path.join(HERE, "yt3d")
ROOT = "/home/claude/he042"
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))


def cover():
    from PIL import Image
    from anim_lib import cover as cov, cinematic
    src = sorted(os.listdir(f"{ROOT}/frames/s1"))[-1]
    bg = Image.open(f"{ROOT}/frames/s1/{src}").convert("RGB").resize((1080, 1920), Image.LANCZOS)
    im = cov(cinematic(bg, light=(560, 1000)), "1944", "שחקן בייסבול יהודי", "נשלח לעצור את הפצצה של היטלר", series="סיפורים יהודיים שלא סיפרו לכם")
    im.convert("RGB").save(os.path.join(HERE, "cover.jpg"), quality=92)


if __name__ == "__main__":
    what = sys.argv[1]
    shots = list(range(1, 10))
    if what == "frames":
        for k in shots:
            subprocess.run(["python3.11", "shots.py", "--", str(k), f"{ROOT}/prev", "8", "preview"], cwd=Y, check=True)
    elif what == "render":
        for k in shots:
            subprocess.run(["python3.11", "shots.py", "--", str(k), f"{ROOT}/frames", "8"], cwd=Y, check=True)
        subprocess.run([sys.executable, "compose.py", "up"] + [str(k) for k in shots], cwd=Y, check=True)
        subprocess.run([sys.executable, "compose.py", "audio"], cwd=Y, check=True)
        subprocess.run([sys.executable, "compose.py", "video"], cwd=Y, check=True)
        # BOG & BOGI presenters overlay (characters/bog-bogi/duo.py), mouth timing from yt3d/duo_tl.json
        subprocess.run(["python3.11", "duo.py", "--", "0", f"{ROOT}/duo", "8", os.path.join(Y, "duo_tl.json")], cwd=os.path.join(HERE, "..", "..", "characters", "bog-bogi"), check=True)
        subprocess.run(["cp", f"{ROOT}/out/042.mp4", os.path.join(HERE, "..", "042.mp4")], check=True)
    elif what == "cover":
        cover()
