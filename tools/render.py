import sys, json, subprocess
from playwright.sync_api import sync_playwright

# usage: render.py seg.json amp.json out.mp4 [audio] | --stills t1,t2,...
seg = json.load(open(sys.argv[1])); amp = json.load(open(sys.argv[2])); out = sys.argv[3]
FPS = 30
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--allow-file-access-from-files"])
    pg = b.new_page(viewport={"width": 1080, "height": 1920})
    import os; HERE=os.path.dirname(os.path.abspath(__file__)); html=open(os.path.join(HERE,"scene.html")).read().replace("LOGO_PATH","file://"+os.path.join(HERE,"logo.png")); open("/tmp/_scene.html","w").write(html); pg.goto("file:///tmp/_scene.html")
    pg.evaluate("([s,a,v])=>{window.SEG=s;window.AMP=a;window.VIDEO=v;}", [seg["seg"], amp, seg.get("video","toilet")])
    pg.wait_for_timeout(500)
    if len(sys.argv) > 4 and sys.argv[4] == "--stills":
        for i, t in enumerate(map(float, sys.argv[5].split(","))):
            pg.evaluate(f"render({t})"); pg.screenshot(path=f"{out}_{i:02d}.jpg", type="jpeg", quality=80)
        sys.exit()
    dur = seg["dur"]; n = int(dur * FPS)
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-"]
    if len(sys.argv) > 4: cmd += ["-i", sys.argv[4], "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        pg.evaluate(f"render({i / FPS})")
        ff.stdin.write(pg.screenshot(type="jpeg", quality=90))
    ff.stdin.close(); ff.wait(); b.close()
