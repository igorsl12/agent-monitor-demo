from __future__ import annotations

import logging

from .db import Opportunity, OpportunityStore

logger = logging.getLogger(__name__)


def extract_opportunities_from_page(url: str) -> list[Opportunity]:
    """Extract simple link-based opportunities with Playwright.

    Adapt the selectors to a site you are allowed to monitor. Respect the
    site's terms, robots.txt, authentication rules and rate limits.
    """
    from playwright.sync_api import sync_playwright

    opportunities: list[Opportunity] = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url, wait_until="domcontentloaded", timeout=30_000)
        links = page.locator("a").evaluate_all(
            """
            elements => elements
              .map(a => ({ title: a.innerText.trim(), url: a.href }))
              .filter(item => item.title && item.url)
            """
        )
        browser.close()

    for item in links:
        opportunities.append(
            Opportunity(title=item["title"][:180], url=item["url"])
        )
    logger.info("extracted %s candidate links from %s", len(opportunities), url)
    return opportunities


def save_new_opportunities(
    store: OpportunityStore, opportunities: list[Opportunity]
) -> list[Opportunity]:
    """Persist only opportunities that were not seen before."""
    new_items = [item for item in opportunities if store.add(item)]
    logger.info("saved %s new opportunities", len(new_items))
    return new_items
