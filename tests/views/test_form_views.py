from datetime import datetime

from webtoolkit import WebLogger, PageRequestObject
from webtoolkit.tests.fakeinternet import FakeInternetTestCase
from utils import PermanentLogger
from src.crawlercontainer import CrawlerContainer
from script_server import app


class FormViewsTest(FakeInternetTestCase):
    """Tests that all HTML form views (no url param) return HTTP 200."""

    def setUp(self):
        self.disable_web_pages()
        self.client = app.test_client()
        WebLogger.web_logger = PermanentLogger()
        if "start_time" not in app.config or app.config["start_time"] is None:
            app.config["start_time"] = datetime.now()
        app.config["crawler_main"].container.clear()

    def _assert_html_200(self, path):
        response = self.client.get(path)
        self.assertEqual(response.status_code, 200, f"{path} returned {response.status_code}")
        self.assertIn("text/html", response.content_type)

    def test_get_form(self):
        self._assert_html_200("/get")

    def test_find_form(self):
        self._assert_html_200("/find")

    def test_ping_form(self):
        self._assert_html_200("/ping")

    def test_contents_form(self):
        self._assert_html_200("/contents")

    def test_rssify_form(self):
        self._assert_html_200("/rssify")

    def test_social_form(self):
        self._assert_html_200("/social")

    def test_link_form(self):
        self._assert_html_200("/link")

    def test_feeds_form(self):
        self._assert_html_200("/feeds")

    def test_scanlinks_form(self):
        self._assert_html_200("/scanlinks")

    def test_scandomains_form(self):
        self._assert_html_200("/scandomains")
