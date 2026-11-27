# -*- coding: utf-8 -*-
"""Screenshot every screen at phone size and check the layout rules.

    pip install playwright
    playwright install chromium
    streamlit run app.py                      # in one terminal
    python scripts/screenshot_pages.py        # in another

Saves to design/screenshots/ (compare with design/mockups/) and prints one
line per check; the exit code is the number of failed checks. Options:
--url (default http://localhost:8501), --width/--height (default 390x844),
--out, --colorblind. Run it on freshly loaded demo data (restart the app):
it only reads, it never sends or accepts anything.
"""
import argparse
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SETTLE_MS = 2500


class Run:
    def __init__(self, page, out):
        self.page, self.out, self.failures = page, out, 0

    def check(self, ok, message):
        print(("  ok    " if ok else "  FAIL  ") + message)
        self.failures += 0 if ok else 1

    def settle(self, extra=0):
        self.page.wait_for_timeout(SETTLE_MS + extra)

    def find(self, selector):
        """Only elements on screen: hidden leftovers of a previous page don't count."""
        return self.page.locator(selector).locator("visible=true")

    def click(self, selector, index=0):
        # hidden "whole card" buttons are transparent: force past visibility checks
        self.find(selector).nth(index).click(force=True)
        self.settle()

    def button(self, text):
        self.page.get_by_role("button", name=text, exact=True).first.click()
        self.settle()

    def tab(self, name):
        self.click(f".st-key-navitem_{name} a")

    def scroll_to(self, bottom):
        self.page.evaluate(
            "b => { const m = document.querySelector('[data-testid=\"stMain\"]'); m.scrollTo(0, b ? m.scrollHeight : 0) }",
            bottom)
        self.page.wait_for_timeout(700)

    def shot(self, name, logged_in=True):
        self.page.screenshot(path=str(self.out / f"{name}.png"))
        print(name)
        self.check(self.page.locator('[data-testid="stException"]').count() == 0, "no error on the page")
        if not logged_in:
            return
        self.check(self.find('[data-testid="stSidebar"]').count() == 0, "no sidebar")
        self.check(self.find(".st-key-hdr_settings button").count() == 1, "settings gear visible")
        bar = self.find(".st-key-bottom_nav").first.bounding_box()
        height = self.page.viewport_size["height"]
        self.check(bar is not None and bar["y"] >= 0 and bar["y"] + bar["height"] <= height + 1,
                   "bottom bar fully visible")

    def nothing_hidden_behind_bar(self, selector):
        """After scrolling to the end, `selector`'s last match sits above the bar."""
        self.scroll_to(True)
        last = self.find(selector).last.bounding_box()
        bar = self.find(".st-key-bottom_nav").first.bounding_box()
        self.check(last is not None and last["y"] + last["height"] <= bar["y"] + 1,
                   f"last element clears the bar ({selector})")


def tour(run, url, colorblind):
    page = run.page
    page.goto(url)
    run.settle(2500)
    run.shot("00-login", logged_in=False)
    run.button("Log in")
    if colorblind:
        # Feed's back button is the way to Welcome (reloading would log out)
        run.button("Save me a seat")
        run.click(".st-key-hdr_settings button")
        page.get_by_text("Colour-blind friendly palette").click()
        run.settle()
        run.tab("feed")
        run.click(".st-key-hdr_back button")
    run.shot("02-welcome")

    run.button("Save me a seat")
    run.shot("03-feed")
    run.nothing_hidden_behind_bar('[class*="st-key-offercard_"], [class*="st-key-moment_"]')
    run.scroll_to(False)

    run.tab("map")
    run.settle(4000)
    run.shot("04-map")
    frame = page.frame_locator(".st-key-mapcanvas iframe")
    pins = frame.locator(".apt-pin")
    run.check(pins.count() > 0, f"map pins drawn ({pins.count()})")
    clicked = False
    for index in range(pins.count()):
        box = pins.nth(index).bounding_box()
        # only pins that aren't under the floating search bar or bottom card
        if box and 150 < box["y"] < page.viewport_size["height"] - 220:
            pins.nth(index).click()
            run.settle(2000)
            clicked = True
            break
    run.check(clicked and page.locator(".st-key-mapcard button").count() > 0,
              "tapping a pin shows the offer card")
    run.shot("04-map-pin-selected")

    run.tab("message")
    run.shot("05-messages")
    run.click('[class*="st-key-msgopen_"] button', 0)
    run.shot("06-chat")

    run.click('.st-key-chatwho button')
    run.shot("07-profile-photos")
    run.click(".st-key-profiletabs button", 1)
    run.shot("08-profile-reviews")

    run.tab("profile")
    run.shot("13-own-profile")
    run.click(".st-key-hdr_settings button")
    run.shot("14-settings")

    run.tab("feed")
    run.click('[class*="st-key-cardtap_"] [class*="st-key-open_"] button')
    run.settle(2000)
    run.shot("12-post-detail")
    run.nothing_hidden_behind_bar(".st-key-detail_cta button")

    run.tab("feed")
    run.click(".st-key-hdr_back button")
    run.button("I'll set the table")
    run.shot("09-offer-home")
    run.click(".st-key-over_host_meal button")
    run.shot("10-host-a-meal")
    run.nothing_hidden_behind_bar(".st-key-submit_offer button")
    run.click(".st-key-hdr_back button")
    run.click(".st-key-over_give_food button")
    run.shot("11-give-away-food")
    run.nothing_hidden_behind_bar(".st-key-submit_offer button")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://localhost:8501")
    parser.add_argument("--width", type=int, default=390)
    parser.add_argument("--height", type=int, default=844)
    parser.add_argument("--out", default=str(ROOT / "design" / "screenshots"))
    parser.add_argument("--colorblind", action="store_true")
    args = parser.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": args.width, "height": args.height},
                                device_scale_factor=2)
        page.set_default_timeout(20000)
        run = Run(page, out)
        tour(run, args.url, args.colorblind)
        browser.close()
    print(f"{run.failures} failed check(s). Screenshots in {out}")
    sys.exit(run.failures)


if __name__ == "__main__":
    main()
