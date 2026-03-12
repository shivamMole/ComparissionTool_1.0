"""Playwright-based browser runner.

Executes a navigation flow against a single site and captures rich page data
at every ``screenshot`` step.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Awaitable, Dict, List, Optional
from urllib.parse import urlparse

from playwright.async_api import async_playwright, Page, BrowserContext

from backend.config import config
from backend.models.flow import FlowAction, FlowStep


@dataclass
class CaptureData:
    screenshot_path: Path
    dom_html: str
    layout_data: Dict[str, Any]
    style_data: Dict[str, Any]
    url: str
    # Extended capture fields
    meta_data: Dict[str, Any] = field(default_factory=dict)
    image_data: List[Dict] = field(default_factory=list)
    icon_data: List[Dict] = field(default_factory=list)
    typography_data: Dict[str, Any] = field(default_factory=dict)
    form_data: List[Dict] = field(default_factory=list)
    heading_data: List[Dict] = field(default_factory=list)
    accessibility_data: Dict[str, Any] = field(default_factory=dict)


ProgressCallback = Callable[[int, int, str, str], Awaitable[None]]


class BrowserRunner:
    def __init__(self, base_url: str, output_dir: Path, viewport: Dict[str, int]) -> None:
        self.base_url = base_url.rstrip("/")
        self.output_dir = output_dir
        self.viewport = viewport
        self.output_dir.mkdir(parents=True, exist_ok=True)

    async def execute_flow(
        self,
        steps: List[FlowStep],
        progress_cb: Optional[ProgressCallback] = None,
    ) -> Dict[str, CaptureData]:
        total = len(steps)
        captures: Dict[str, CaptureData] = {}

        async with async_playwright() as pw:
            browser = await pw.chromium.launch(headless=config.HEADLESS)
            context: BrowserContext = await browser.new_context(
                viewport=self.viewport,
                ignore_https_errors=True,
            )
            context.set_default_timeout(config.BROWSER_TIMEOUT_MS)
            context.set_default_navigation_timeout(config.NAVIGATION_TIMEOUT_MS)
            page: Page = await context.new_page()

            for step in steps:
                if progress_cb:
                    await progress_cb(
                        step.step, total,
                        f"Executing step {step.step}/{total}: {step.action.value}"
                        + (f" {step.selector_or_url}" if step.selector_or_url else ""),
                        self.base_url,
                    )
                await self._execute_step(page, step)
                update = await self._maybe_capture(page, step)
                if update:
                    captures.update(update)

            await browser.close()
        return captures

    # ── Step execution ────────────────────────────────────────────────────

    async def _execute_step(self, page: Page, step: FlowStep) -> None:
        action = step.action

        if action == FlowAction.NAVIGATE:
            url = step.selector_or_url or self.base_url
            if url.startswith("http://") or url.startswith("https://"):
                # Rewrite the host to this runner's base URL, preserving path + query.
                # This allows the same flow (generated from source URLs) to run
                # correctly against the target site.
                parsed = urlparse(url)
                path_q = parsed.path
                if parsed.query:
                    path_q += "?" + parsed.query
                url = self.base_url + path_q
            elif url.startswith("/"):
                url = self.base_url + url
            await page.goto(url, wait_until="load")

        elif action == FlowAction.CLICK:
            await page.click(step.selector_or_url)

        elif action == FlowAction.FILL:
            await page.fill(step.selector_or_url, step.value or "")

        elif action == FlowAction.SELECT:
            await page.select_option(step.selector_or_url, step.value or "")

        elif action == FlowAction.HOVER:
            await page.hover(step.selector_or_url)

        elif action == FlowAction.SCROLL:
            coords = step.value or "0,0"
            x_str, y_str = coords.split(",", 1)
            await page.evaluate(f"window.scrollTo({int(x_str.strip())}, {int(y_str.strip())})")

        elif action == FlowAction.WAIT:
            await page.wait_for_timeout(int(step.value or step.wait_ms or 1000))

        elif action == FlowAction.ASSERT_TEXT:
            locator = page.locator(step.selector_or_url)
            await locator.wait_for(state="visible")
            text = await locator.inner_text()
            if (step.value or "") not in text:
                raise AssertionError(f"Step {step.step}: '{step.value}' not found in {step.selector_or_url}")

        elif action == FlowAction.ASSERT_VISIBLE:
            await page.locator(step.selector_or_url).wait_for(state="visible")

        if step.wait_ms:
            await page.wait_for_timeout(step.wait_ms)

    # ── Capture ───────────────────────────────────────────────────────────

    async def _maybe_capture(self, page: Page, step: FlowStep) -> Optional[Dict[str, CaptureData]]:
        if step.action != FlowAction.SCREENSHOT:
            return None

        name = step.screenshot_name
        screenshot_path = self.output_dir / f"{name}.png"

        # ── Pre-screenshot stabilization ──────────────────────────────────
        # 1. Wait for network to go idle (lazy images, async JS, XHR).
        #    Use a short timeout so a chatty page doesn't stall indefinitely.
        try:
            await page.wait_for_load_state("networkidle", timeout=10_000)
        except Exception:
            pass  # proceed after timeout – best-effort

        # 2. Wait for web fonts to finish loading.
        try:
            await page.evaluate("() => document.fonts.ready")
        except Exception:
            pass

        # 3. Freeze CSS animations and transitions so both runs capture the
        #    same visual frame regardless of wall-clock time.
        try:
            await page.add_style_tag(content=(
                "*, *::before, *::after {"
                "  animation-play-state: paused !important;"
                "  animation-duration: 0.001ms !important;"
                "  animation-delay: 0s !important;"
                "  transition-duration: 0.001ms !important;"
                "  transition-delay: 0s !important;"
                "}"
            ))
        except Exception:
            pass

        # 4. Scroll to top so layout y-coordinates are consistent.
        try:
            await page.evaluate("window.scrollTo(0, 0)")
        except Exception:
            pass

        # 5. Brief settle wait for cookie banners / lazy-loaded content.
        await page.wait_for_timeout(config.SCREENSHOT_STABILIZE_MS)
        # ─────────────────────────────────────────────────────────────────

        await page.screenshot(path=str(screenshot_path), full_page=True)

        dom_html       = await page.content()
        layout_data    = await self._capture_layout(page)
        style_data     = await self._capture_styles(page)
        meta_data      = await self._capture_meta(page)
        image_data     = await self._capture_images(page)
        icon_data      = await self._capture_icons(page)
        typography_data = await self._capture_typography(page)
        form_data      = await self._capture_forms(page)
        heading_data   = await self._capture_headings(page)
        accessibility_data = await self._capture_accessibility(page)

        return {
            name: CaptureData(
                screenshot_path=screenshot_path,
                dom_html=dom_html,
                layout_data=layout_data,
                style_data=style_data,
                url=page.url,
                meta_data=meta_data,
                image_data=image_data,
                icon_data=icon_data,
                typography_data=typography_data,
                form_data=form_data,
                heading_data=heading_data,
                accessibility_data=accessibility_data,
            )
        }

    # ── Individual capture methods ────────────────────────────────────────

    async def _capture_layout(self, page: Page) -> Dict[str, Any]:
        return await page.evaluate("""() => {
            const result = {};
            const sel = 'a,button,input,select,textarea,h1,h2,h3,h4,h5,h6,p,img,svg,nav,header,footer,main,section,article,aside,form,table,ul,ol,li,span,div[class],label';
            document.querySelectorAll(sel).forEach((el, idx) => {
                const rect = el.getBoundingClientRect();
                const scrollY = window.scrollY || 0;
                const id  = el.id ? '#' + el.id : '';
                const cls = el.className && typeof el.className === 'string'
                    ? '.' + el.className.trim().split(/\\s+/)[0] : '';
                const key = el.tagName.toLowerCase() + id + cls + '[' + idx + ']';
                result[key] = {
                    x: Math.round(rect.x),
                    y: Math.round(rect.y + scrollY),
                    width: Math.round(rect.width),
                    height: Math.round(rect.height),
                    visible: rect.width > 0 && rect.height > 0
                };
            });
            return result;
        }""")

    async def _capture_styles(self, page: Page) -> Dict[str, Any]:
        css_props = config.CSS_PROPERTIES
        return await page.evaluate("""(props) => {
            const result = {};
            const sel = 'a,button,h1,h2,h3,h4,h5,h6,p,nav,header,footer,input,select,textarea,label,li,td,th,span,section,article,main';
            document.querySelectorAll(sel).forEach((el, idx) => {
                const cs = window.getComputedStyle(el);
                const id  = el.id ? '#' + el.id : '';
                const cls = el.className && typeof el.className === 'string'
                    ? '.' + el.className.trim().split(/\\s+/)[0] : '';
                const key = el.tagName.toLowerCase() + id + cls + '[' + idx + ']';
                result[key] = {};
                props.forEach(p => { result[key][p] = cs.getPropertyValue(p); });
            });
            return result;
        }""", css_props)

    async def _capture_meta(self, page: Page) -> Dict[str, Any]:
        """Page title, meta tags, Open Graph, canonical, favicon."""
        return await page.evaluate("""() => {
            const q = (sel, attr='content') => {
                const el = document.querySelector(sel);
                return el ? (el[attr] || el.getAttribute(attr) || '') : '';
            };
            return {
                title:           document.title || '',
                description:     q('meta[name="description"]'),
                keywords:        q('meta[name="keywords"]'),
                author:          q('meta[name="author"]'),
                robots:          q('meta[name="robots"]'),
                viewport:        q('meta[name="viewport"]'),
                og_title:        q('meta[property="og:title"]'),
                og_description:  q('meta[property="og:description"]'),
                og_image:        q('meta[property="og:image"]'),
                og_url:          q('meta[property="og:url"]'),
                og_type:         q('meta[property="og:type"]'),
                twitter_title:   q('meta[name="twitter:title"]'),
                twitter_desc:    q('meta[name="twitter:description"]'),
                twitter_image:   q('meta[name="twitter:image"]'),
                canonical:       q('link[rel="canonical"]', 'href'),
                favicon:         q('link[rel*="icon"]', 'href'),
                charset:         (document.characterSet || ''),
                lang:            document.documentElement.lang || '',
            };
        }""")

    async def _capture_images(self, page: Page) -> List[Dict]:
        """All <img> elements with src, alt, and dimensions."""
        return await page.evaluate("""() => {
            return Array.from(document.querySelectorAll('img')).map((img, idx) => {
                const rect = img.getBoundingClientRect();
                return {
                    index:          idx,
                    src:            img.src || img.getAttribute('src') || '',
                    alt:            img.alt || '',
                    title:          img.title || '',
                    natural_width:  img.naturalWidth || 0,
                    natural_height: img.naturalHeight || 0,
                    display_width:  Math.round(rect.width),
                    display_height: Math.round(rect.height),
                    loading:        img.loading || '',
                    visible:        rect.width > 0 && rect.height > 0,
                };
            });
        }""")

    async def _capture_icons(self, page: Page) -> List[Dict]:
        """SVG icons, icon-font <i> elements, and img-based icons."""
        return await page.evaluate("""() => {
            const icons = [];
            // SVG icons
            document.querySelectorAll('svg').forEach((svg, idx) => {
                const rect = svg.getBoundingClientRect();
                if (rect.width === 0 && rect.height === 0) return;
                const pathData = Array.from(svg.querySelectorAll('path'))
                    .map(p => p.getAttribute('d') || '').join('|').substring(0, 150);
                icons.push({
                    type:       'svg',
                    identifier: svg.getAttribute('aria-label') || svg.id || pathData || 'svg[' + idx + ']',
                    aria_label: svg.getAttribute('aria-label') || svg.querySelector('title')?.textContent || '',
                    width:      Math.round(rect.width),
                    height:     Math.round(rect.height),
                });
            });
            // Icon-font elements (Font Awesome, Material Icons, etc.)
            document.querySelectorAll('i[class], span[class*="icon"], span[class*="Icon"]').forEach((el, idx) => {
                const rect = el.getBoundingClientRect();
                if (rect.width === 0 && rect.height === 0) return;
                icons.push({
                    type:       'icon-font',
                    identifier: el.className,
                    aria_label: el.getAttribute('aria-label') || el.getAttribute('title') || '',
                    width:      Math.round(rect.width),
                    height:     Math.round(rect.height),
                });
            });
            // Small images used as icons (width < 50px)
            document.querySelectorAll('img').forEach((img, idx) => {
                const rect = img.getBoundingClientRect();
                if (rect.width > 0 && rect.width <= 48 && rect.height <= 48) {
                    icons.push({
                        type:       'img-icon',
                        identifier: img.alt || img.src.split('/').pop() || 'icon-img[' + idx + ']',
                        aria_label: img.alt || '',
                        width:      Math.round(rect.width),
                        height:     Math.round(rect.height),
                    });
                }
            });
            return icons;
        }""")

    async def _capture_typography(self, page: Page) -> Dict[str, Any]:
        """Representative computed typography per element type."""
        typo_props = config.TYPOGRAPHY_PROPERTIES
        return await page.evaluate("""(props) => {
            const tags = ['h1','h2','h3','h4','h5','h6','p','a','button','label','li','td','th','span','input','select','textarea'];
            const result = {};
            tags.forEach(tag => {
                const el = document.querySelector(tag);
                if (!el) return;
                const cs = window.getComputedStyle(el);
                result[tag] = {};
                props.forEach(p => { result[tag][p] = cs.getPropertyValue(p); });
            });
            return result;
        }""", typo_props)

    async def _capture_forms(self, page: Page) -> List[Dict]:
        """All form elements with labels, placeholders, and options."""
        return await page.evaluate("""() => {
            const forms = [];
            document.querySelectorAll('form').forEach((form, fIdx) => {
                const fields = [];
                form.querySelectorAll('input, select, textarea, button[type="submit"]').forEach(el => {
                    const labelEl = el.id
                        ? document.querySelector('label[for="' + el.id + '"]')
                        : el.closest('label');
                    const options = el.tagName === 'SELECT'
                        ? Array.from(el.options).map(o => o.text.trim())
                        : [];
                    fields.push({
                        tag:         el.tagName.toLowerCase(),
                        type:        el.type || el.tagName.toLowerCase(),
                        name:        el.name || '',
                        id:          el.id || '',
                        placeholder: el.placeholder || '',
                        label:       labelEl ? labelEl.textContent.trim() : '',
                        required:    el.required || false,
                        disabled:    el.disabled || false,
                        value_type:  el.tagName === 'SELECT' ? 'select' : (el.type || 'text'),
                        options:     options,
                    });
                });
                forms.push({
                    id:     form.id || ('form[' + fIdx + ']'),
                    action: form.action || '',
                    method: form.method || 'get',
                    fields: fields,
                });
            });
            return forms;
        }""")

    async def _capture_headings(self, page: Page) -> List[Dict]:
        """Ordered list of all headings (h1–h6) with level and text."""
        return await page.evaluate("""() => {
            return Array.from(document.querySelectorAll('h1,h2,h3,h4,h5,h6')).map((el, idx) => ({
                level: el.tagName.toLowerCase(),
                text:  el.textContent.trim().substring(0, 200),
                index: idx,
            }));
        }""")

    async def _capture_accessibility(self, page: Page) -> Dict[str, Any]:
        """Alt texts, ARIA labels, roles, and tab order hints."""
        return await page.evaluate("""() => {
            const images_with_alt    = [];
            const images_without_alt = [];
            document.querySelectorAll('img').forEach(img => {
                const entry = { src: img.src, alt: img.alt };
                (img.alt ? images_with_alt : images_without_alt).push(entry);
            });

            const aria_labels = Array.from(document.querySelectorAll('[aria-label]')).map(el => ({
                tag:   el.tagName.toLowerCase(),
                id:    el.id || '',
                label: el.getAttribute('aria-label'),
            }));

            const aria_roles = Array.from(document.querySelectorAll('[role]')).map(el => ({
                tag:  el.tagName.toLowerCase(),
                id:   el.id || '',
                role: el.getAttribute('role'),
            }));

            const aria_described = Array.from(document.querySelectorAll('[aria-describedby]')).map(el => ({
                tag: el.tagName.toLowerCase(),
                id:  el.id || '',
                describedby: el.getAttribute('aria-describedby'),
            }));

            const focusable = document.querySelectorAll(
                'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]'
            ).length;

            return {
                images_with_alt,
                images_without_alt,
                aria_labels,
                aria_roles,
                aria_described,
                focusable_elements: focusable,
                lang: document.documentElement.lang || '',
            };
        }""")
