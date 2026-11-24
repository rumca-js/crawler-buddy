from datetime import datetime
import tracemalloc

from webtoolkit import PageRequestObject, WebLogger
from webtoolkit.tests.fakeinternet import FakeInternetTestCase
from utils import PermanentLogger
from src.crawlercontainer import CrawlerContainer
from src.webtools import Url
from script_server import app


class HtmlNavigationViewsTest(FakeInternetTestCase):
    def setUp(self):
        self.disable_web_pages()
        self.client = app.test_client()
        if not tracemalloc.is_tracing():
            tracemalloc.start()
        WebLogger.web_logger = PermanentLogger()
        if "start_time" not in app.config or app.config["start_time"] is None:
            app.config["start_time"] = datetime.now()
        # Clean container state
        app.config["crawler_main"].container.clear()

    def test_index_view(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Crawler Buddy", response.data)

    def test_info_view(self):
        response = self.client.get("/info")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Crawlers", response.data)

    def test_memory_view(self):
        response = self.client.get("/memory")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Memory", response.data)

    def test_system_view(self):
        response = self.client.get("/system")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"System", response.data)

    def test_history_view_empty(self):
        response = self.client.get("/history")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"No history yet!", response.data)

    def test_history_view_populated(self):
        url = Url("https://multiple-favicons.com/page.html")
        url.get_response()
        all_properties = url.get_all_properties()

        request = PageRequestObject("https://example.com")
        app.config["crawler_main"].container.add(
            crawl_type=CrawlerContainer.CRAWL_TYPE_GET,
            request=request,
            data=all_properties,
        )

        response = self.client.get("/history")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"History", response.data)

    def test_queue_view(self):
        response = self.client.get("/queue")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Queue", response.data)

    def test_debug_view_disabled(self):
        app.config["configuration"].data["debug"] = False
        response = self.client.get("/debug")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Cannot access this view", response.data)

    def test_debug_view_enabled(self):
        app.config["configuration"].data["debug"] = True
        WebLogger.debug("Test log message")
        response = self.client.get("/debug")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Debug", response.data)

    def test_entry_rules_view(self):
        response = self.client.get("/entry-rules")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Entry rules", response.data)

    def test_about_view(self):
        response = self.client.get("/about")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"About", response.data)
