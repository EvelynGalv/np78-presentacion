"""Screenshot the final state of every slide, and a contact sheet comparing with the PDF."""
import asyncio, glob
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw
OUT = '/home/claude/deck/finals'
import os; os.makedirs(OUT, exist_ok=True)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--no-proxy-server'])
        pg = await b.new_page(viewport={'width': 960, 'height': 540})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://127.0.0.1:8765/_test.html', wait_until='commit')
        await pg.wait_for_timeout(3000)
        await pg.evaluate("document.getElementById('ctrl').style.display='none';0")
        await pg.evaluate("window.__deck.T.progress(1);0")
        await pg.screenshot(path=f'{OUT}/s01.png')
        for n in range(1, 31):
            await pg.evaluate(f"window.__deck.goTo({n});0")
            for _ in range(50):
                await pg.wait_for_timeout(100)
                if await pg.evaluate(f"window.__deck.cur==={n}"):
                    break
            await pg.evaluate("window.__deck.T.progress(1);0")
            await pg.wait_for_timeout(150)
            await pg.screenshot(path=f'{OUT}/s{n+1:02d}.png')
        print('errors:', errs)
        await b.close()
    fs = sorted(glob.glob(f'{OUT}/s*.png'))
    W, H = 480, 270
    sheet = Image.new('RGB', (W * 2 * 2, H * 16), 'white'); d = ImageDraw.Draw(sheet)
    for k, f in enumerate(fs):
        n = k + 1
        a = Image.open(f).convert('RGB').resize((W, H))
        o = Image.open(f'/home/claude/work/prev2/p-{n:02d}.png').convert('RGB').resize((W, H))
        x = (k % 2) * W * 2; y = (k // 2) * H
        sheet.paste(a, (x, y)); sheet.paste(o, (x + W, y))
        d.rectangle([x, y, x + 30, y + 20], fill='yellow'); d.text((x + 4, y + 4), str(n), fill='black')
    sheet.save('/home/claude/deck/finals_sheet.jpg', quality=80)

asyncio.run(main())
