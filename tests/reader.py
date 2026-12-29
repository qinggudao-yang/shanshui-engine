"""Open the sample atlas and confirm search plus click-to-read."""
from pathlib import Path
import sys

from playwright.sync_api import sync_playwright


def main(source):
    with sync_playwright() as play:
        browser = play.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(Path(source).resolve().as_uri())
        page.wait_for_function("typeof birth!=='undefined' && birth>0 && live.length>0")
        page.wait_for_function("document.getElementById('splash').hidden")
        assert page.title() == "纸上"
        page.keyboard.press("/")
        page.fill("#query", "长卷")
        page.keyboard.press("Enter")
        page.wait_for_function("topScene()?.a.n==='长卷' && deep.open>.98")
        text = page.evaluate("document.body.innerText")
        prose = page.evaluate("topScene().a.prose && topScene().a.prose.join('')")
        assert prose and "完整段落写在正文里" in prose
        page.keyboard.press("Escape")
        page.wait_for_function("!mounted()")
        assert not errors, errors
        browser.close()
    print("sample reader OK")


if __name__ == "__main__":
    main(sys.argv[1])
