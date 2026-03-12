"""Automatic site crawler using Playwright.

Performs a BFS crawl from a start URL, following internal links only,
up to ``max_pages`` pages.  Returns an ordered list of unique URLs found.

The crawler is intentionally lightweight: it only loads each page to extract
``<a href>`` links — no screenshots, no heavy DOM capture.  It therefore
finishes quickly and the result is used to build the comparison flow.
"""

from __future__ import annotations

import re
from collections import deque
from typing import Callable, Awaitable, List, Optional
from urllib.parse import urljoin, urlparse, urlunparse

from playwright.async_api import async_playwright

from backend.config import config


# Schemes that should never be followed
_SKIP_SCHEMES = {"mailto", "tel", "javascript", "data", "blob", "ftp", "file"}


def _normalise(url: str, base: str) -> Optional[str]:
    """Resolve *url* relative to *base*, strip fragment; return None if invalid."""
    try:
        full = urljoin(base, url)
        parsed = urlparse(full)
        if parsed.scheme in _SKIP_SCHEMES:
            return None
        if parsed.scheme not in ("http", "https"):
            return None
        # Drop fragment; keep path + query
        clean = urlunparse(parsed._replace(fragment=""))
        # Normalise trailing slash: treat /foo and /foo/ as the same
        path = parsed.path.rstrip("/") or "/"
        clean = urlunparse(parsed._replace(path=path, fragment=""))
        return clean
    except Exception:
        return None


def _same_domain(url: str, base_parsed: urlparse) -> bool:
    parsed = urlparse(url)
    # Accept exact match or sub-domains of the same registered domain
    return parsed.netloc == base_parsed.netloc


def url_to_name(url: str, base_url: str, seen_names: set) -> str:
    """Convert a URL path into a safe, unique screenshot name."""
    parsed = urlparse(url)
    path = parsed.path.strip("/")

    if not path:
        name = "homepage"
    else:
        # Replace non-alphanumeric chars (except hyphen) with underscore
        name = re.sub(r"[^a-zA-Z0-9\-]", "_", path)
        # Collapse repeated underscores
        name = re.sub(r"_+", "_", name).strip("_")
        # Truncate long names
        name = name[:60]

    # Include query string hint when pages differ only by query
    if parsed.query:
        q_hint = re.sub(r"[^a-zA-Z0-9]", "_", parsed.query)[:20]
        name = f"{name}__{q_hint}"

    # Ensure uniqueness by appending a counter
    base_name = name
    counter = 2
    while name in seen_names:
        name = f"{base_name}_{counter}"
        counter += 1

    seen_names.add(name)
    return name


async def crawl(
    start_url: str,
    max_pages: int = None,
    progress_cb: Optional[Callable[[int, str], Awaitable[None]]] = None,
) -> List[str]:
    """Crawl *start_url* and return a list of discovered internal URLs (BFS order).

    Parameters
    ----------
    start_url:
        The root URL to start crawling from.
    max_pages:
        Maximum number of pages to visit.  Defaults to ``config.MAX_CRAWL_PAGES``.
    progress_cb:
        Optional async callback ``(pages_found: int, message: str) -> None``
        called after each page is crawled.

    Returns
    -------
    List[str]
        Ordered list of discovered unique URLs, starting with *start_url*.
    """
    if max_pages is None:
        max_pages = config.MAX_CRAWL_PAGES

    start_url = start_url.rstrip("/")
    base_parsed = urlparse(start_url)

    visited: list[str] = []
    visited_set: set[str] = set()
    queue: deque[str] = deque([start_url])
    visited_set.add(start_url)

    async with async_playwright() as pw:
        browser = await pw.chromium.launch(headless=config.HEADLESS)
        context = await browser.new_context(
            viewport=config.VIEWPORT_DESKTOP,
            ignore_https_errors=True,
        )
        context.set_default_timeout(config.BROWSER_TIMEOUT_MS)
        context.set_default_navigation_timeout(config.NAVIGATION_TIMEOUT_MS)
        page = await context.new_page()

        while queue and len(visited) < max_pages:
            url = queue.popleft()
            try:
                await page.goto(url, wait_until="domcontentloaded")
                if config.CRAWL_WAIT_MS:
                    await page.wait_for_timeout(config.CRAWL_WAIT_MS)

                visited.append(url)

                if progress_cb:
                    await progress_cb(
                        len(visited),
                        f"Crawling page {len(visited)}: {url}",
                    )

                # Extract all <a href> links
                hrefs: list[str] = await page.evaluate("""() => {
                    return Array.from(document.querySelectorAll('a[href]'))
                        .map(a => a.href)
                        .filter(h => h && !h.startsWith('#'));
                }""")

                for href in hrefs:
                    norm = _normalise(href, url)
                    if norm is None:
                        continue
                    if config.CRAWL_SAME_DOMAIN_ONLY and not _same_domain(norm, base_parsed):
                        continue
                    if norm not in visited_set and len(visited) + len(queue) < max_pages * 2:
                        visited_set.add(norm)
                        queue.append(norm)

            except Exception:
                # Page failed to load — skip and continue
                continue

        await browser.close()

    return visited
