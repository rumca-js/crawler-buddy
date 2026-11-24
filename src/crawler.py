"""
Main crawler
"""
import subprocess
import psutil
import json
from datetime import datetime, timedelta
import time
import traceback

from webtoolkit import (
  WebLogger,
  RemoteServer,
  UrlLocation,
  HTTP_STATUS_CODE_EXCEPTION,
  HTTP_STATUS_CODE_SERVER_TOO_MANY_REQUESTS,
  HTTP_STATUS_CODE_SERVER_DATA_NOT_READY,
)

from src import webtools
from src.configuration import Configuration
from src import CrawlerContainer
from src import CrawlerData


def get_all_properties__too_many_requests(error_text):
    all_properties = [{"name": "Response", "data": {
        "status_code" : HTTP_STATUS_CODE_SERVER_TOO_MANY_REQUESTS,
        "errors" :  [error_text],
    }}]
    return all_properties


def get_all_properties__data_not_ready(error_text):
    all_properties = [{"name": "Response", "data": {
        "status_code" : HTTP_STATUS_CODE_SERVER_DATA_NOT_READY,
        "errors" :  [error_text],
    }}]
    return all_properties


def get_all_properties__error(error_text):
    all_properties = [{"name": "Response", "data": {
        "status_code" : HTTP_STATUS_CODE_EXCEPTION,
        "errors" :  [error_text],
    }}]
    return all_properties


def get_all_properties__exc(E, error_text):
    e_str = str(E)

    exc_text = traceback.format_exc()

    stack_lines = traceback.format_stack()
    stack_string = "".join(stack_lines)

    error_full_text = e_str + " " + error_text + " exc text:" + exc_text + " stack:" + stack_string

    all_properties = [{"name": "Response", "data": {
        "status_code" : HTTP_STATUS_CODE_EXCEPTION,
        "errors" :  [error_full_text],
    }}]
    return all_properties


class CrawlerTypeGet(object):
    def __init__(self, container, crawl_item):
        self.container = container
        self.crawl_item = crawl_item

    def run(self):
        request = self.crawl_item.get_request()
        url = request.url

        try:
            # TODO
            #webtools.WebConfig.start_display()
            all_properties = self.run_internal(url, request)
        except Exception as E:
            WebLogger.exc(
                E,
                info_text="Exception when calling GET {} {}".format(url, request),
            )
            all_properties = get_all_properties__exc(E, "Cannot obtain GET information")

        # TODO
        #if webtools.SeleniumDriver.counter == 0 and webtools.WebConfig.count_chrom_processes() > 10:
        #    webtools.WebConfig.kill_chrom_processes()
        #    webtools.WebConfig.kill_xvfb_processes()

        return all_properties

    def run_internal(self, url, request=None):
        request = self.crawl_item.get_request()
        url = request.url

        page_url = webtools.Url(url=url, request=request)
        page_url.request.settings["crawl_id"] = self.crawl_item.crawl_id

        all_properties = None
        try:
            print("Running:{}, with:{}".format(url, request))

            response = page_url.get_response()
            all_properties = page_url.get_all_properties(include_social=False)

            if all_properties is None:
                all_properties = get_all_properties__error("Cannot obtain GET data")

            page_url.close()
        except Exception as E:
            WebLogger.exc(
                E, info_text="Exception when calling GET {}".format(url)
            )
            all_properties = get_all_properties__exc(E, "Cannot obtain GET information")

        self.container.update(crawl_id=self.crawl_item.crawl_id, data=all_properties)

        return all_properties


class CrawlerTypeSocialData(object):
    def __init__(self, container, crawl_item):
        self.container = container
        self.crawl_item = crawl_item

    def run(self):
        return self.run_internal()

    def run_internal(self):
        url = self.crawl_item.get_url()
        request = self.crawl_item.request

        all_properties = None
        try:
            page_url = webtools.Url(url)
            social_data = page_url.get_social_properties()

            if social_data is None:
                all_properties = get_all_properties__error("Cannot obtain social data")
            elif hasattr(social_data, "to_dict"):
                all_properties = social_data.to_dict()
            else:
                all_properties = social_data

            page_url.close()
        except Exception as E:
            WebLogger.exc(
                E, info_text="Exception when calling SOCIAL {}".format(url)
            )
            all_properties = get_all_properties__exc(E, "Cannot obtain social data")

        self.container.update(crawl_id=self.crawl_item.crawl_id, data=all_properties)
        return all_properties


def crawler_builder(container, crawl_item):
    if crawl_item.crawl_type == CrawlerContainer.CRAWL_TYPE_GET:
        crawl = CrawlerTypeGet(container=container, crawl_item = crawl_item)
    elif crawl_item.crawl_type == CrawlerContainer.CRAWL_TYPE_SOCIALDATA:
        crawl = CrawlerTypeSocialData(container=container, crawl_item=crawl_item)
    return crawl


class Crawler(object):
    """
    Crawler
    """
    def __init__(self, container=None, wait_for_responses=True):
        """ Constructor """
        self.configuration = Configuration()
        self.multi_process = False

        """
        We cannot allow to run 100x of yt-dlp. We need to keep it real.
        Configurable because people might want more.
        """

        row_size = self.configuration.get("max_history_records")

        self.container = container

        self.data = CrawlerData(self.configuration)
        self.wait_for_responses_flag = wait_for_responses

    def get_request_data(self, request):
        self.data.set_request(request)
        return self.data.get_request_data()

    def get_page_url(self, url, request):
        """ """

        page_url = webtools.Url(url, request=request)
        return page_url

    def get_crawl_with_method(self, crawl_type, request, force=False):
        url = request.url

        if not url:
            all_properties = [{"name": "Response", "data": {
                "status_code" : HTTP_STATUS_CODE_EXCEPTION,
                "errors" :  ["No url provided"],
            }}]
            return all_properties

        if not self.is_supported(url):
            WebLogger.error(
                info_text=f"{url} Unsupported url".format(url)
            )
            all_properties = get_all_properties__error(f"URL:{url}: Unsupported url")
            return all_properties

        if not force:
            things = self.container.get(crawl_type=crawl_type, request=request)
            if things:
                if things.data is None:
                    if self.wait_for_responses_flag:
                        data = self.wait_for_response(things.crawl_id)
                        if data:
                            return data
                    return get_all_properties__data_not_ready("Not yet ready")

                return things.data

        crawl_id = self.container.crawl(crawl_type=crawl_type, request=request)
        if crawl_id is None:
            WebLogger.error(
                info_text=f"{url} Cannot crawl".format(url)
            )
            all_properties = get_all_properties__too_many_requests(f"URL:{url}: Cannot crawl")
            return all_properties

        request.settings["crawl_id"] = crawl_id

        if self.multi_process:
            if self.wait_for_responses_flag:
                data = self.wait_for_response(crawl_id)
                if data:
                    return data
            all_properties = get_all_properties__data_not_ready("Data are not yet ready. Waiting for crawl response")
        else:
            crawl_item = self.container.get(crawl_id)
            crawl = crawler_builder(self.container, crawl_item)
            data = crawl.run()
            if data:
                return data
            all_properties = get_all_properties__data_not_ready("Data are not yet ready. Waiting for crawl response")
        return all_properties

    def is_supported(self, url):
        location = UrlLocation(url)
        return location.is_protocolled_link()

    def get_social_properties(self, server_request, url):
        #url = server_request.args.get("url")
        force = server_request.args.get("force")

        request = self.get_request_data(server_request)
        if not request:
            return None
        if not request.client_id:
            request.client_id = str(getattr(server_request, "remote_addr", ""))

        result = self.get_crawl_with_method(request=request, crawl_type=CrawlerContainer.CRAWL_TYPE_SOCIALDATA, force=force)

        return result

    def get_all_properties(self, server_request, headers=False, ping=False):
        #url = server_request.args.get("url")
        force = server_request.args.get("force")

        request = self.get_request_data(server_request)
        if not request:
            return None
        if not request.client_id:
            request.client_id = str(getattr(server_request, "remote_addr", ""))

        result = self.get_crawl_with_method(request=request, crawl_type=CrawlerContainer.CRAWL_TYPE_GET, force=force)
        return result

    def wait_for_response(self, crawl_id):
        """
        Waits until response is obtained.
        crawl_item.data is "all properties".

        We keep client up to request timeout.
        Though queue might be long, at it may be a long time to obtain data.
        The client can disconnect if he wants to in the meantime.
        
        @note Flask server could keep that request forever.
              if the crawling request was removed we need to bail out.
              we do not need to wait for that any more.
        """
        crawl_url = None
        start_time = datetime.now()
        wait_time_s = self.get_timeout_timedelta()

        while True:
            try:
                crawl_item = self.container.get(crawl_id=crawl_id)
                if crawl_item is None:
                    WebLogger.debug(f"Request was removed ID:{crawl_id}")
                    return

                if crawl_item.data is not None:
                    return crawl_item.data

                request = crawl_item.get_request()
                if request:
                    if request.timeout_s and request.timeout_s > 0:
                        wait_time_s = request.timeout_s

                diff = datetime.now() - start_time

                if diff.total_seconds() > wait_time_s:
                    crawl_url = crawl_item.get_url()
                    WebLogger.error(f"URL:{crawl_url}: Timeout on waiting for response")
                    return

                time.sleep(10)
            except Exception as E:
                WebLogger.exc(E)
                return

    def set_multi_process(self):
        self.multi_process = True

    def get_timeout_timedelta(self):
        return timedelta(minutes=5)
