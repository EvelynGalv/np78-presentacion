"""Record deck: args = steps like 'intro' (slide 1 intro) or 'goto:1'. Output MP4 + frames."""
import asyncio, os, subprocess, sys, shutil
from playwright.async_api import async_playwright
OUT = '/home/claude/deck/rec'
FPS = 25
steps = sys.argv[1].split(',')
mp4 = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/deck/preview.mp4'
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--no-proxy-server'])
        pg = await b.new_page(viewport={'width': 960, 'height': 540})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://127.0.0.1:8765/_test.html', wait_until='commit')
        await pg.wait_for_timeout(2500)
        await pg.evaluate("document.getElementById('ctrl').style.display='none';0")
        k = 0
        for st in steps:
            if st.startswith('goto:'):
                n_ = int(st[5:])
                await pg.evaluate(f"window.__deck.goTo({n_});0")
                for _ in range(80):
                    await pg.wait_for_timeout(100)
                    if await pg.evaluate(f"window.__deck.cur==={n_}"):
                        break
            elif st == 'intro':
                await pg.evaluate("window.__deck.T.restart();0")
            dur = await pg.evaluate("window.__deck.T.duration()")
            n = int(FPS * (dur + .6))
            for i in range(n + 1):
                await asyncio.wait_for(pg.evaluate(f'window.__deck.T.pause().seek({i/FPS},false);document.getAnimations().forEach(a=>{{a.pause();a.currentTime={k*1000/FPS}}});0'), 10)
                await pg.screenshot(path=f'{OUT}/f{k:04d}.jpg', type='jpeg', quality=88, timeout=10000)
                k += 1
        print('errors:', errs, 'frames:', k)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', f'{OUT}/f%04d.jpg',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', mp4], check=True)

asyncio.run(main())
