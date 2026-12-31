"""Five example shots. python3 shots.py NAME [NAME..]"""
import football3d as f, time, math, sys
ISR = dict(shirt=(245, 248, 255), shorts=(35, 75, 190), trim=(30, 80, 200), ncol=(30, 80, 200))
SWE = dict(shirt=(250, 205, 30), shorts=(20, 60, 150), trim=(20, 60, 160), ncol=(20, 60, 160), hair=(150, 110, 60))
GK = dict(shirt=(40, 160, 100), shorts=(20, 24, 30), trim=(20, 30, 30), ncol=(255, 230, 120), gloves=(245, 245, 245), num="1", hairstyle="curly")
P = f.Player
def side(t=.13):   # low tracking camera in front of the runner, far stand and roof lamps behind; he runs towards the goal (-z)
    z = 34 - 6 * t; a = t * 11.5; dr = .62 + .22 * abs(math.sin(a / 2))
    return f.render(f.Cam((1.45 - .5 * t, .40, z - 3.6 + .4 * t), (0, .82, z), fov=57, blur=5, at=(370, 930)), [P((0, 0, z), yaw=math.pi - .12, pose=f.run(t), face="focus", num="10", **ISR), P((-2.7, 0, z + 2.6 + .7 * t), yaw=math.pi - .1, pose=f.run(t + .22), num="4", face="wow", skin=(160, 105, 70), **SWE)], ball=(.12, .115, z - dr), spin=(-a * 1.4, .4, 0), t=t)
def close(t=0.):
    return f.render(f.Cam((-.45, 1.30 + .1 * t, 14.5 - .3 * t), (0, 1.27, 12), fov=40, blur=11, at=(400, 830)), [P((0, 0, 12), yaw=.0, pose=f.cheer(t), face="joy", num="10", **ISR)], goal=False, t=t)
def behind(t=.62):  # behind the net: shot, keeper dives, ball bulges the net. From here screen-left is +x
    th = .42; q = min(1, t / th); bx, by, bz = .1 + .75 * q, .4 + 1.65 * q - .5 * q * (1 - q), 9.5 - 10.9 * q; u = t - th; bg = 0.
    if u > 0: bg = .62 * math.exp(-u * 2.2) * min(1, u / .07); bz = -1.02 - bg; by = max(.13, 1.95 - 4.2 * max(0, u - .12) ** 2); bx = .85
    pd = f.dive(max(0, t - .12), 1); pd["up"] -= 1.0 * max(0, t - .55) ** 2 * 3 ; pd["up"] = max(-.22, pd["up"])
    return f.render(f.Cam((.35, .95 + .1 * t, -6.6 + .4 * t), (.1, 1.30, 0), fov=44, blur=3, at=(500, 860), roll=.02 * math.exp(-max(0, u) * 6) * math.sin(u * 60) if u > 0 else 0), [P((-.75 + .8 * min(1, max(0, t - .12) / .5), 0, .5), yaw=0, pose=pd, **{**GK, "face": "wow"}), P((-.75, 0, 9.6), yaw=math.pi, pose=f.kick(.3 + t) if t < .5 else f.mix(f.kick(.8), f.cheer(t), f.ease((t - .5) / .2)), num="10", face="joy" if u > 0 else "focus", **ISR), P((1.9, 0, 11.2 - 3 * t), yaw=math.pi - .3, pose=f.run(t), num="4", face="wow", **SWE)], ball=(bx, by, bz), spin=(t * 20, t * 6, 0), hit=(.85, 1.95), bulge=bg, net_blur=.8, t=t)
def shoulder(t=.17):  # over the striker's shoulder, number on the back
    q = max(0, t - f.KICK_T); b = (.12 + 1.2 * q, .115 + 3.6 * q, 11.4 - 24 * q)
    return f.render(f.Cam((1.35 - .2 * t, 1.25, 15.6 - .5 * t), (.12, .82, 12), fov=50, blur=1.5, roll=-.03, at=(400, 940)), [P((-.02, 0, 12), yaw=math.pi - .1, pose=f.kick(t), num="10", **ISR), P((-.5, 0, .5), yaw=0, pose=f.ready(t), face="focus", **GK)], ball=b, spin=(-q * 40, .3, 0), t=t)
def high(t=.0):   # crane shot, sunset
    pl = [(-2.2, 12.6, 2.8), (2.4, 8.6, 3.6), (2.6, 12.4, 3.3), (-2.8, 7.2, 2.4)]
    return f.render(f.Cam((-4 - t, 6.6, 21), (.2, .3, 8.0), fov=42, at=(470, 860)), [P((0, 0, 11.6), yaw=math.pi, pose=f.kick(.3), num="10", **ISR), P((0, 0, .5), pose=f.ready(.1), **GK)] + [P((x, 0, z), yaw=y, pose=f.run(.2 * x + t), num=str(i + 2), **(SWE if i % 2 else ISR)) for i, (x, z, y) in enumerate(pl)], ball=(.1, .3, 10.6), look="sunset", t=t)
if __name__ == "__main__":
    f.render(f.Cam((0, 1, 6), (0, 1, 0)), [P((0, 0, 1))], ball=(0, .1, 2))
    for n in sys.argv[1:] or ["side", "close", "behind", "shoulder", "high"]:
        t = time.time(); im = globals()[n](); print(n, round(time.time() - t, 2), "s"); im.save(f"still_{n}.jpg", quality=93)
