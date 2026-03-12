"""Link comparison: extract and diff all hyperlinks between source and target pages."""

from __future__ import annotations

from typing import List
from urllib.parse import urlparse, urljoin

from bs4 import BeautifulSoup

from backend.models.comparison import LinkDiffResult


def _extract_links(html: str, base_url: str = "") -> List[str]:
    """Return sorted list of unique normalised href values from anchor tags."""
    soup = BeautifulSoup(html, "lxml")
    links: set[str] = set()
    for tag in soup.find_all("a", href=True):
        href = tag["href"].strip()
        if not href or href.startswith(("#", "javascript:", "mailto:", "tel:")):
            continue
        # Resolve relative URLs when base is provided
        if base_url and not urlparse(href).scheme:
            href = urljoin(base_url, href)
        # Strip fragment
        parsed = urlparse(href)
        normalised = parsed._replace(fragment="").geturl()
        links.add(normalised)
    return sorted(links)


def compare(
    source_html: str,
    target_html: str,
    screenshot_name: str,
    source_base_url: str = "",
    target_base_url: str = "",
) -> LinkDiffResult:
    src_links = _extract_links(source_html, source_base_url)
    tgt_links = _extract_links(target_html, target_base_url)

    src_set = set(src_links)
    tgt_set = set(tgt_links)

    return LinkDiffResult(
        screenshot_name=screenshot_name,
        source_links=src_links,
        target_links=tgt_links,
        missing_in_target=sorted(src_set - tgt_set),
        extra_in_target=sorted(tgt_set - src_set),
    )
