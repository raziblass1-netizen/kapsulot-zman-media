"""Video 046 – NORAD Santa tracker 1955: a misprinted phone number in a Sears ad, a boy's call on the red hotline of Col. Harry Shoup (CONAD) (קצר, קפסולה מהירה, תלת מימד, בוג ובוגי, קול ברירת מחדל של Speko).
Same 3D toy-diorama pipeline as videos/044 (yt3d/shots.py + world.py + compose.py, Blender Cycles via `pip install bpy`).
usage:
  python3 prep_audio.py; python3 make_video.py frames | render | cover
"""
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); Y = os.path.join(HERE, "yt3d")
ROOT = "/home/claude/he046"
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))


def cover():
    from PIL import Image
    from anim_lib import cover as cov, cinematic
    src = sorted(os.listdir(f"{ROOT}/frames/s1"))[-1]
    bg = Image.open(f"{ROOT}/frames/s1/{src}").convert("RGB").resize((1080, 1920), Image.LANCZOS)
    im = cov(cinematic(bg, light=(560, 1000)), "1955", "ילד חייג לסנטה", "וענה לו הצבא", series="קפסולה מהירה")
    im.convert("RGB").save(os.path.join(HERE, "cover.jpg"), quality=92)


if __name__ == "__main__":
    what = sys.argv[1]
    shots = [int(x) for x in sys.argv[2:]] or list(range(1, 6))
    if what == "frames":
        for k in shots:
            subprocess.run(["python3.11", "shots.py", "--", str(k), f"{ROOT}/prev", "8", "preview"], cwd=Y, check=True)
    elif what == "shots":
        for k in shots:
            subprocess.run(["python3.11", "shots.py", "--", str(k), f"{ROOT}/frames", "8"], cwd=Y, check=True)
    elif what == "render":
        subprocess.run([sys.executable, "compose.py", "up"] + [str(k) for k in shots], cwd=Y, check=True)
        subprocess.run([sys.executable, "compose.py", "audio"], cwd=Y, check=True)
        subprocess.run([sys.executable, "compose.py", "video"], cwd=Y, check=True)
        subprocess.run(["cp", f"{ROOT}/out/046.mp4", os.path.join(HERE, "..", "046.mp4")], check=True)
    elif what == "cover":
        cover()
