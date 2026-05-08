"""Explore sciencedirect.com article page for PDF links."""
import asyncio
from playwright.async_api import async_playwright

async def main():
    pw = await async_playwright().start()
    browser = await pw.chromium.connect_over_cdp("http://localhost:9222")
    ctx = browser.contexts[0]
    page = await ctx.new_page()
    await page.goto("https://www.sciencedirect.com/science/article/pii/S0092867426003958", timeout=60000, wait_until="domcontentloaded")
    await page.wait_for_timeout(5000)

    print(f"URL: {page.url}")

    links = await page.evaluate("""() => {
        const links = document.querySelectorAll('a');
        return Array.from(links).map(a => ({
            href: a.getAttribute('href') || '',
            text: a.innerText.trim().substring(0, 60),
            visible: a.offsetParent !== null,
            class: a.className.substring(0, 100),
            id: a.id || ''
        }));
    }""")

    print(f"Total links: {len(links)}")
    print()
    for i, l in enumerate(links):
        low = (l["href"] + l["text"]).lower()
        if any(k in low for k in ["pdf", "download"]):
            print(f'[{i}] vis={l["visible"]} text="{l["text"]}" href="{l["href"]}" id="{l["id"]}"')

    # Check for Elsevier-specific patterns
    print()
    print("=== Elsevier-specific checks ===")
    for sel in ['a#downloadLink', 'a.download-link', 'button#downloadLink', 'a[aria-label*="PDF"]', 'a[aria-label*="Download"]', 'a.accessbar-utility-download']:
        try:
            els = await page.query_selector_all(sel)
            for el in els:
                href = await el.get_attribute("href")
                text = await el.inner_text()
                print(f"  {sel}: href={href} text={text.strip()[:40]}")
        except:
            pass

    await page.close()
    await pw.stop()

asyncio.run(main())
