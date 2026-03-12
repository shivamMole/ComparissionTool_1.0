"""Text/content comparison using BeautifulSoup4 and difflib.

Supports cross-language mode: when source and target are in different
languages (e.g. English vs Spanish), the target text is translated to
the source language before comparison, so missing/added sections surface
even across translated sites.
"""

from __future__ import annotations

import difflib
from typing import List, Optional

from bs4 import BeautifulSoup

from backend.models.comparison import TextChange, TextDiffResult

# Tags whose text content we care about
_TEXT_TAGS = {
    "h1", "h2", "h3", "h4", "h5", "h6",
    "p", "li", "td", "th", "label", "button",
    "a", "span", "strong", "em", "caption",
}


def _extract_text_blocks(html: str) -> List[str]:
    """Return a de-duplicated, ordered list of visible text blocks from HTML."""
    soup = BeautifulSoup(html, "lxml")
    for tag in soup(["script", "style", "noscript", "head"]):
        tag.decompose()

    blocks: list[str] = []
    seen: set[str] = set()
    for tag in soup.find_all(_TEXT_TAGS):
        text = tag.get_text(separator=" ", strip=True)
        if text and text not in seen:
            seen.add(text)
            blocks.append(text)
    return blocks


def _detect_language(text: str) -> Optional[str]:
    """Detect the language of a text sample. Returns ISO 639-1 code or None."""
    try:
        from langdetect import detect, LangDetectException
        return detect(text)
    except Exception:
        return None


def _translate_blocks(blocks: List[str], target_lang: str) -> List[str]:
    """Translate a list of text blocks to target_lang (best-effort).

    Uses deep-translator (GoogleTranslator, no API key required).
    Falls back to original text if translation fails for any block.
    """
    try:
        from deep_translator import GoogleTranslator
        translator = GoogleTranslator(source="auto", target=target_lang)
        translated: List[str] = []
        for block in blocks:
            try:
                # Google Translate has a ~5000 char limit per request
                chunk = block[:4900] if len(block) > 4900 else block
                result = translator.translate(chunk)
                translated.append(result if result else block)
            except Exception:
                translated.append(block)
        return translated
    except ImportError:
        return blocks
    except Exception:
        return blocks


def compare(
    source_html: str,
    target_html: str,
    screenshot_name: str,
    cross_language: bool = False,
) -> TextDiffResult:
    """Compare text content of two HTML pages.

    Args:
        source_html: Raw HTML from the source site.
        target_html: Raw HTML from the target site.
        screenshot_name: Identifier for this comparison step.
        cross_language: If True, translate target text to source language
            before diffing so cross-lingual migrations are validated
            structurally (e.g. English source vs Spanish target).
    """
    src_blocks = _extract_text_blocks(source_html)
    tgt_blocks = _extract_text_blocks(target_html)

    # Cross-language: translate target blocks to the source language
    tgt_blocks_for_diff = tgt_blocks
    detected_src_lang: Optional[str] = None
    detected_tgt_lang: Optional[str] = None

    if cross_language and src_blocks and tgt_blocks:
        src_sample = " ".join(src_blocks[:10])
        tgt_sample = " ".join(tgt_blocks[:10])
        detected_src_lang = _detect_language(src_sample)
        detected_tgt_lang = _detect_language(tgt_sample)

        # Only translate when languages actually differ
        if detected_src_lang and detected_tgt_lang and detected_src_lang != detected_tgt_lang:
            tgt_blocks_for_diff = _translate_blocks(tgt_blocks, detected_src_lang)

    src_set = set(src_blocks)
    tgt_set = set(tgt_blocks_for_diff)

    added = [b for b in tgt_blocks_for_diff if b not in src_set]
    removed = [b for b in src_blocks if b not in tgt_set]

    changed: List[TextChange] = []
    matcher = difflib.SequenceMatcher(None, src_blocks, tgt_blocks_for_diff, autojunk=False)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "replace":
            src_chunk = src_blocks[i1:i2]
            tgt_chunk = tgt_blocks_for_diff[j1:j2]
            for s, t in zip(src_chunk, tgt_chunk):
                if s != t:
                    changed.append(TextChange(source=s, target=t))

    return TextDiffResult(
        screenshot_name=screenshot_name,
        source_text_blocks=src_blocks,
        target_text_blocks=tgt_blocks,  # always store the originals
        added=added,
        removed=removed,
        changed=changed,
    )
