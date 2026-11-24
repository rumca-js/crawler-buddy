import json
from datetime import datetime

from webtoolkit import WebLogger, PageRequestObject
from webtoolkit.tests.fakeinternet import FakeInternetTestCase
from utils import PermanentLogger
from src.crawlercontainer import CrawlerContainer
from script_server import app


class ApiViewsTest(FakeInternetTestCase):
    def setUp(self):
        self.disable_web_pages()
        self.client = app.test_client()
        WebLogger.web_logger = PermanentLogger()
        if "start_time" not in app.config or app.config["start_time"] is None:
            app.config["start_time"] = datetime.now()
        app.config["crawler_main"].container.clear()

    # -------------------------------------------------------------------------
    # Ticket 004: success endpoints (200)
    # -------------------------------------------------------------------------

    def test_api_history(self):
        response = self.client.get("/api/history")
        self.assertEqual(response.status_code, 200)
        self.assertIn("application/json", response.content_type)
        data = json.loads(response.data)
        self.assertIsInstance(data, list)

    def test_api_info(self):
        response = self.client.get("/api/info")
        self.assertEqual(response.status_code, 200)
        self.assertIn("application/json", response.content_type)
        data = json.loads(response.data)
        self.assertIn("crawlers", data)
        self.assertIn("properties", data)

    def test_api_clear(self):
        response = self.client.get("/api/clear")
        self.assertEqual(response.status_code, 200)
        self.assertIn("application/json", response.content_type)
        data = json.loads(response.data)
        self.assertTrue(data.get("success"))

    # -------------------------------------------------------------------------
    # Ticket 004: missing-parameter → 400 contracts
    # -------------------------------------------------------------------------

    def test_api_find_no_params_returns_400(self):
        response = self.client.get("/api/find")
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertFalse(data.get("success"))

    def test_api_remove_no_index_returns_400(self):
        response = self.client.get("/api/remove")
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertFalse(data.get("success"))

    def test_api_get_no_url_returns_400(self):
        response = self.client.get("/api/get")
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertFalse(data.get("success"))

    def test_api_scanlinks_no_url_returns_400(self):
        response = self.client.get("/api/scanlinks")
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertFalse(data.get("success"))

    def test_api_scandomains_no_url_returns_400(self):
        response = self.client.get("/api/scandomains")
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertFalse(data.get("success"))

    def test_api_feeds_no_url_returns_400(self):
        response = self.client.get("/api/feeds")
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertFalse(data.get("success"))

    def test_api_link_no_url_returns_400(self):
        response = self.client.get("/api/link")
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertFalse(data.get("success"))

    def test_api_archives_no_url_returns_400(self):
        response = self.client.get("/api/archives")
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertFalse(data.get("success"))

    def test_api_social_no_url_returns_400(self):
        response = self.client.get("/api/social")
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertFalse(data.get("success"))

    def test_set_no_body_returns_400(self):
        response = self.client.post("/set", data=b"", content_type="application/json")
        self.assertEqual(response.status_code, 400)

    # -------------------------------------------------------------------------
    # Ticket 005: success flows with mocked container data
    # -------------------------------------------------------------------------

    def _add_crawl_item(self, url="https://example.com"):
        """Add a minimal crawl item to the container and return its crawl_id."""
        request = PageRequestObject(url)
        all_properties = [
            {"name": "Properties", "data": {"link": url, "title": "Example"}},
            {"name": "Response", "data": {"status_code": 200, "request": {"url": url, "crawler_name": "MockCrawler"}}},
        ]
        crawl_id = app.config["crawler_main"].container.add(
            crawl_type=CrawlerContainer.CRAWL_TYPE_GET,
            request=request,
            data=all_properties,
        )
        return crawl_id

    def test_api_find_with_valid_index_returns_200(self):
        crawl_id = self._add_crawl_item()
        response = self.client.get(f"/api/find?index={crawl_id}")
        self.assertEqual(response.status_code, 200)
        self.assertIn("application/json", response.content_type)

    def test_api_find_with_valid_url_returns_200(self):
        self._add_crawl_item("https://example.com")
        response = self.client.get("/api/find?url=https://example.com")
        self.assertEqual(response.status_code, 200)
        self.assertIn("application/json", response.content_type)

    def test_api_remove_with_valid_index_returns_200(self):
        crawl_id = self._add_crawl_item()
        response = self.client.get(f"/api/remove?index={crawl_id}")
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data.get("success"))

    def test_api_history_populated_returns_list(self):
        self._add_crawl_item()
        response = self.client.get("/api/history")
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIsInstance(data, list)
        self.assertGreater(len(data), 0)
