from playwright.sync_api import sync_playwright, Error as PlaywrightError

from webtoolkit import (
    PageResponseObject,
    CrawlerInterface,
    WebToolsTimeoutException,
    HTTP_STATUS_CODE_EXCEPTION,
    HTTP_STATUS_CODE_CONNECTION_ERROR,
    HTTP_STATUS_CODE_SERVER_ERROR,
    HTTP_STATUS_CODE_TIMEOUT,
    WebLogger,
)


class PlaywrightCrawler(CrawlerInterface):
    def run_internal(self):
        self.headless = True
        self._playwright = None
        self._browser = None

        return self._run_with_playwright()

    def _ensure_browser(self):
        """Lazily starts Playwright and a browser instance for repeated calls."""
        if self._playwright is None:
            self._playwright = sync_playwright().start()
        if self._browser is None or not self._browser.is_connected():
            self._browser = self._playwright.chromium.launch(headless=self.headless)
        return self._browser

    def _run_with_playwright(self):
        browser = self._ensure_browser()
        context = browser.new_context(
            #user_agent=getattr(self.request, "user_agent", None),
            user_agent=None,
            #extra_http_headers=getattr(self.request, "headers", None) or {},
            extra_http_headers={},
        )
        page = context.new_page()

        try:
            #method = getattr(self.request, "method", "GET").upper()
            method = "GET"
            timeout_ms = self.request.timeout_s * 1000

            response = page.goto(
                self.request.url,
                wait_until="networkidle",  # or "domcontentloaded" for faster/streaming pages
                timeout=timeout_ms,
            )

            status_code = response.status if response is not None else HTTP_STATUS_CODE_SERVER_ERROR
            final_url = response.url if response is not None else page.url
            html = page.content()

            return PageResponseObject(
                self.request.url,
                text=html,
                status_code=status_code,
                request_url=final_url,
            )
        except PlaywrightError as exc:
            self.add_exc(exc)
            return PageResponseObject(
                self.request.url,
                text=None,
                status_code=HTTP_STATUS_CODE_SERVER_ERROR,
                request_url=page.url or self.request.url,
            )
        finally:
            # Always clean up the per-request page/context so repeated run() calls stay isolated
            page.close()
            context.close()

    def close(self):
        """Call when finished with the fetcher to release browser & driver processes."""
        if self._browser is not None:
            self._browser.close()
            self._browser = None
        if self._playwright is not None:
            self._playwright.stop()
            self._playwright = None

    def __del__(self):
        try:
            self.close()
        except Exception:
            pass

    def is_valid(self) -> bool:
        """
        Returns indication if crawler is available
        """
        return True
