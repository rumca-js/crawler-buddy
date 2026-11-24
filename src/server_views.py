from pathlib import Path
import tracemalloc
import gc
from flask import (
    Blueprint,
    request,
    jsonify,
    Response,
    current_app
)
import html
import base64
from datetime import datetime

from webtoolkit import (
    HttpPageHandler,
    WebLogger,
    RemoteUrl,
    RemoteServer,
    PageRequestObject,
    PageResponseObject,
    ContentLinkParser,
    DomainCache,
    HTTP_STATUS_CODE_CONNECTION_ERROR,
    json_to_response,
)
from src import webtools
from src.webtools import WebConfig
from src.views import (
    get_select_widget,
    get_entry_html,
    get_crawl_data,
    level2color,
    rssify,
    get_html,
)
from src import CrawlerContainer, EntryRules
from src.webtools import Url
from utils.systemmonitoring import (
    get_hardware_info,
    get_memory_info,
    count_files_in_directory,
)


views = Blueprint('views', __name__)


def get_crawlers():
    result = [""]

    config = current_app.config['configuration'].get_crawler_config()
    for item in config:
        name = item["crawler_name"]
        result.append(name)

    return result


def get_handlers():
    handlers = [""]
    request_obj = PageRequestObject("")
    for handler in Url(url="", request=request_obj).get_handlers():
        handlers.append(handler.__name__)

    return handlers


def get_requests(server_request):
    url = server_request.args.get("url")
    crawler_name = server_request.args.get("crawler_name")
    if crawler_name == "None":
        crawler_name = None
    if crawler_name == "":
        crawler_name = None
    handler_name = server_request.args.get("handler_name")
    if handler_name == "None":
        handler_name = None
    if handler_name == "":
        handler_name = None
    crawl_id = server_request.args.get("crawl_id")
    if crawl_id == "None":
        crawl_id = None
    if crawl_id == "":
        crawl_id = None

    request = PageRequestObject(url)
    request.crawler_name = crawler_name
    request.handler_name = handler_name

    if crawl_id:
        request.settings["crawl_id"] = crawl_id

    return request


def get_crawler_text():
    text = ""

    config = current_app.config['configuration'].get_crawler_config()
    for item in config:
        name = item["crawler_name"]
        settings = item["settings"]
        text += "<div>Name:{} Settings:{}</div>\n".format(
            name, settings
        )

    return text


def get_crawling_form(title, action_url, id=""):
    crawlers = get_crawlers()
    handlers = get_handlers()

    crawler_select_html = get_select_widget("crawler_name", crawlers)
    handler_select_html = get_select_widget("handler_name", handlers)

    form_html = f"""
        <h1>{title}</h1>
        <form action="{action_url}?id={id}" method="get">
            <label for="url">URL</label><br>
            <input type="url" id="url" name="url" required autofocus><br><br>

            {crawler_select_html}
            {handler_select_html}

            <button type="submit">Submit</button>
        </form>
        """

    return form_html


def get_link_form(title, action_url, id=""):
    form_html = f"""
        <h1>{title}</h1>
        <form action="{action_url}?id={id}" method="get">
            <label for="url">URL:</label><br>
            <input type="text" id="url" name="url" required autofocus><br><br>
            <button type="submit">Submit</button>
        </form>
        """

    return form_html


@views.route("/")
def index():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    if not id:
        id = ""

    # fmt: off

    command_links = []
    command_links.append({"link" : "/info", "name":"Info", "description":"shows configuration"})
    command_links.append({"link" : "/memory", "name":"Memory", "description":"shows memory state"})
    command_links.append({"link" : "/system", "name":"System monitoring", "description":"system monitoring"})
    command_links.append({"link" : "/entry-rules", "name":"Entry rules", "description":"shows entry rules"})
    command_links.append({"link" : "/about", "name":"About", "description":"About"})

    operational_links = []
    operational_links.append({"link" : "/get", "name":"Get", "description":"get web page crawl information"})
    operational_links.append({"link" : "/ping", "name":"Ping", "description":"get ping result"})
    operational_links.append({"link" : "/link", "name":"Link", "description":"get link formats, canonical, etc."})
    operational_links.append({"link" : "/feeds", "name":"Feeds", "description":"get link feeds"})
    operational_links.append({"link" : "/scanlinks", "name":"Scan links", "description":"scan for links"})
    operational_links.append({"link" : "/scandomains", "name":"Scan domains", "description":"scan for domains"})
    operational_links.append({"link" : "/social", "name":"Social data", "description":"get social data"})
    operational_links.append({"link" : "/contents", "name":"Contents form", "description":"get web page contents"})
    operational_links.append({"link" : "/rssify", "name":"RSSify", "description":"get RSS for link"})

    mgmt_links = []
    mgmt_links.append({"link" : "/history", "name":"History", "description":"crawl history"})
    mgmt_links.append({"link" : "/queue", "name":"Queue", "description":"queue"})
    mgmt_links.append({"link" : "/find", "name":"Find", "description":"find response"})
    mgmt_links.append({"link" : "/debug", "name":"Debug", "description":"debug information"})

    api_links = []
    api_links.append({"link" : "/api/get", "name":"Get", "description":"Crawl data: page text, status"})
    api_links.append({"link" : "/api/social", "name":"Social data", "description":"Social data, likes, dislikes"})
    api_links.append({"link" : "/api/link", "name":"Links", "description":"link information"})
    api_links.append({"link" : "/api/archives", "name":"Archive links", "description":"links to archives, digital libraries"})
    api_links.append({"link" : "/api/feeds", "name":"Feeds", "description":"feeds information"})
    api_links.append({"link" : "/api/ping", "name":"Ping", "description":"Ping response"})
    api_links.append({"link" : "/api/scanlinks", "name":"Scan links", "description":"links scan"})
    api_links.append({"link" : "/api/scandomains", "name":"Scan domains", "description":"Links domain scan"})
    api_links.append({"link" : "/contentsr", "name":"Contents response", "description":"returns page contents, as if read by a browser"})
    api_links.append({"link" : "/rssifyr", "name":"RSSifyr", "description":"returns information, readable by feed clients"})
    api_links.append({"link" : "/api/find", "name":"Find in history", "description":"returns information about history entry"})
    api_links.append({"link" : "/api/history", "name":"History", "description":"History"})
    api_links.append({"link" : "/api/clear", "name":"Clear history", "description":"remove all history entries"})
    api_links.append({"link" : "/api/remove", "name":"Remove history", "description":"remove one history entry"})
    api_links.append({"link" : "/api/info", "name":"Info", "description":"Crawling capabilities information"})

    # fmt: on

    text = ""

    text += """<h1>System</h1>"""

    for link_data in command_links:
        link = link_data["link"]
        name = link_data["name"]
        description = link_data["description"]

        text += f"""<div><a href="{link}?id={id}">{name}</a> - {description}</div>"""

    text += "<h2>Management</h2>"

    for link_data in mgmt_links:
        link = link_data["link"]
        name = link_data["name"]
        description = link_data["description"]

        text += f"""<div><a href="{link}?id={id}">{name}</a> - {description}</div>"""

    text += "<h2>Forms</h2>"

    for link_data in operational_links:
        link = link_data["link"]
        name = link_data["name"]
        description = link_data["description"]

        text += f"""<div><a href="{link}?id={id}">{name}</a> - {description}</div>"""

    text += "<h2>API</h2>"

    for link_data in api_links:
        link = link_data["link"]
        name = link_data["name"]
        description = link_data["description"]

        text += f"""<div><a href="{link}?id={id}">{name}</a> - {description}</div>"""

    version = current_app.config['configuration'].__version__

    text += """<p>"""
    text += f"""Version:{version}"""
    text += """</p>"""

    return get_html(id=id, body=text, title="Crawler Buddy", index=True)


@views.route("/info")
def info():
    id = request.args.get("id")
    configuration = current_app.config['configuration']

    if not configuration.is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    text = """
    <h1>Crawlers</h1>
    """

    text += get_crawler_text()

    text += "<h2>Configuration</h2>"
    for key, value in current_app.config['configuration'].data.items():
        text += "<div>{}:{}</div>".format(key, value)

    text += "<h2>System</h2>"
    size = current_app.config['crawler_main'].container.get_size()
    records_size = current_app.config['crawler_main'].container.records_size
    time_span = current_app.config['crawler_main'].container.time_cache_m
    logs_len = len(WebLogger.web_logger.permanent_data)


    text += "<div>{}:{}</div>".format("History size", size)
    text += "<div>{}:{}</div>".format("Records size", records_size)
    text += "<div>{}:{}</div>".format("Logs len", logs_len)
    text += "<div>{}:{}</div>".format("Time cache [m]", time_span)

    start_time = current_app.config['start_time']
    time_diff = datetime.now() - start_time

    seconds = time_diff.seconds
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60

    text += "<div>{}:{}</div>".format("Start time", start_time)
    text += "<div>{}:{}:{}:{}</div>".format("Operation time [HMS]",
                                      hours,
                                      minutes,
                                      seconds)

    domain_length = 0
    domain_max_length = 0
    if DomainCache.object:
        domain_length = DomainCache.object.get_length()
    if DomainCache.object:
        domain_max_length = DomainCache.object.get_max_length()
    text += f"<div>Domain_length {domain_length}/{domain_max_length}</div>"

    runner = current_app.config["task_runner"]
    threads_size = 0
    running_ids_len = 0
    if runner:
        threads_size = runner.get_size()
        running_ids_len = len(runner.running_ids)

    number_of_storage_files = count_files_in_directory(str(configuration.get_storage_path()))
    no_crawls = current_app.config['crawler_main'].container.get_no_crawls()

    if runner:
        text += f"<div>Processing Thread: {runner.is_thread_ok()}</div>"
        text += f"<div>Running IDS: {running_ids_len}</div>"
        text += f"<div>Running futures: {runner.get_size()}</div>"
    text += f"<div>Storage files: {number_of_storage_files}</div>"
    text += f"<div>Number of crawls: {no_crawls}</div>"

    process_count = webtools.WebConfig.count_chrom_processes()
    text += "<div>{}:{}</div>".format("Chrome processes", process_count)
    text += "<div>{}:{}</div>".format("Selenium count", webtools.SeleniumDriver.counter)

    chromedriver_path = Path("/usr/bin/chromedriver")
    if chromedriver_path.exists():
        text += "<div>Chromedriver at {} exists".format(chromedriver_path)
    else:
        text += "<div>Chromedriver at {} does not exist".format(chromedriver_path)

    return get_html(id=id, body=text, title="Info")


@views.route("/memory")
def memory():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    text = "<h2>Memory</h2>"
    memory = get_memory_info()
    for key, value in memory.items():
        text += f"<div>{key} {value}</div>"

    len_objects = len(gc.get_objects())
    text += f"<div>Python GC objects: {len_objects}"

    snapshot = tracemalloc.take_snapshot()

    total_bytes = sum(stat.size for stat in snapshot.statistics('traceback'))
    text += f"<div>Total memory in snapshot: {total_bytes / 10**6:.2f} MB</div>"

    if current_app.config['configuration'].is_trace():
        text += "<h2>Trace summary</h2>"
        traced_memory = tracemalloc.get_traced_memory()[0] / 1024 / 1024
        text += f"<div>Traced memory[MB]: {traced_memory}"

    text += "<h2>Tracemalloc snapshot use</h2>"

    top = snapshot.statistics('lineno')
    for stat in top[:20]:
        text += f"<div>{stat}</div>"

    return get_html(id=id, body=text, title="Memory")


@views.route("/api/info")
def api_info():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    text = """
    <h1>Crawlers</h1>
    """

    all = {}
    crawlers = []
    properties = {}

    config = current_app.config['configuration'].get_crawler_config()
    for item in config:
        crawlers.append(item)

    for aproperty, value in current_app.config['configuration'].data.items():
        properties[str(aproperty)] = str(value)

    all["crawlers"] = crawlers
    all["properties"] = properties

    return jsonify(all)


@views.route("/history")
def history():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    clear_all = request.args.get("clear")
    if clear_all:
        current_app.config['crawler_main'].container.clear()

    text = ""

    text += "<h1>History</h1>\n"

    history_items = current_app.config['crawler_main'].container.get_ready_items()

    if len(history_items) == 0:
        text += "<div>No history yet!</div>"
    else:
        text += '<h2><a href="/history?clear=1">Clear all</a></h2>'
        text += display_history(history_items)
    return get_html(id=id, body=text, title="History")


@views.route("/api/history")
def api_history():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    json_history = []

    if current_app.config['crawler_main'].container.get_size() == 0:
        return json_history

    for crawl_data in reversed(current_app.config['crawler_main'].container.get_ready_items()):
        crawl_type = crawl_data.crawl_type
        timestamp = crawl_data.timestamp
        crawl_id = crawl_data.crawl_id
        all_properties = crawl_data.data

        page_request = crawl_data.get_request()
        url = None
        if page_request:
            url = page_request.url

        if crawl_type != CrawlerContainer.CRAWL_TYPE_GET:
            continue

        json_history.append(
            {"datetime": timestamp, "url": str(url), "properties": all_properties}
        )

    return jsonify(json_history)


@views.route("/debug")
def debug():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    if not current_app.config['configuration'].is_set("debug"):
        return get_html(id=id, body="Cannot access this view", title="Error")

    text = """
    <h1>Debug</h1>
    """

    for items in reversed(WebLogger.web_logger.permanent_data):
        level = items[0]
        timestamp = items[1]
        info_text = items[2]
        detail_text = items[3]
        user = items[4]

        if info_text:
            info_text = html.escape(info_text)

        color = level2color(level)

        text += '<div style="margin-bottom: 1em;">\n'
        text += f'<div>[{timestamp}] <span style="background-color:{color}">Level:{level}</span> {info_text}</div>\n'

        if detail_text:
            detail_text = html.escape(detail_text)
            text += "<pre>{}</pre>\n".format(detail_text)
        text += "</div>\n"

    return get_html(id=id, body=text, title="Debug")


@views.route("/set", methods=["POST"])
def set_response():
    data = request.json
    if not data:
        return jsonify({"success": False, "error": "Missing 'Contents'"}), 400

    all_properties = None

    try:
        url = request.args.get("url")
        crawler_name = request.args.get("crawler_name")

        page_request = get_requests(request)
        if not page_request:
            return jsonify({"success": False, "error": "No page request'"}), 400

        u = set_response_impl(request)

        p = u.handler.get_page_handler()

        u.request.crawler_name = crawler_name
        all_properties = u.get_all_properties()

        if all_properties:
            crawl_id = current_app.config['crawler_main'].container.add(crawl_type=CrawlerContainer.CRAWL_TYPE_GET, data=all_properties, request=page_request)

            WebLogger.debug(f"Added crawl_id {crawl_id}")
        else:
            return jsonify({"success": False, "error": "No properties'"}), 400

    except Exception as E:
        WebLogger.exc(E, "Cannot set data")
        return jsonify({"success": False, "error": "Cannot set data'"}), 400

    if all_properties:
        return jsonify(all_properties)
    else:
        return jsonify({"success": False, "error": "Cannot set data'"}), 400


def set_response_impl(request):
    # id = request.args.get("id")
    # if not current_app.config['configuration'].is_allowed(id):
    #    return get_html(id=id, body="Cannot access this view", title="Error")

    response_data = request.json
    if not response_data:
        return None

    response = json_to_response(response_data)

    url = response.request.url

    u = webtools.Url(url)
    u.handler = HttpPageHandler(url)
    u.handler.response = response

    return u


@views.route("/find", methods=["GET"])
def find():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    url = request.args.get("url")
    crawler_name = request.args.get("crawler_name")
    handler_name = request.args.get("handler_name")

    page_request = get_requests(request)

    if not page_request:
        form_html = get_crawling_form("Find", "/api/find", id)

        return get_html(id=id, body=form_html, title="Find")
    else:
        crawler_data = current_app.config['crawler_main'].container.get(
            request=page_request
        )

        if not crawler_data:
            return get_html(
                id=id, body="Cannot find any entry matching data", title="Find"
            )

        index = crawler_data.crawl_id 
        timestamp = crawler_data.timestamp 
        all_properties = crawler_data.data 

        entry_text = get_entry_html(id, crawl_data)

        return get_html(id=id, body=entry_text, title=url)


@views.route("/api/find", methods=["GET"])
def api_find():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    page_request = get_requests(request)
    crawl_id = request.args.get("index")
    if crawl_id == "None":
        crawl_id = None
    if crawl_id == "":
        crawl_id = None

    if crawl_id:
        try:
            crawl_id = int(crawl_id)
        except Exception as E:
            pass

    crawler_data = current_app.config['crawler_main'].container.get(
        crawl_id=crawl_id, request=page_request,
    )

    if not crawler_data:
        return jsonify({"success": False, "error": f"No properties found {crawl_id} {page_request}"}), 400

    index = crawler_data.crawl_id
    timestamp = crawler_data.timestamp
    all_properties = crawler_data.data

    if not all_properties:
        return jsonify({"success": False, "error": "No properties found"}), 400

    return jsonify(all_properties)


@views.route("/api/remove", methods=["GET"])
def api_remove():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    index = request.args.get("index")

    if index:
        index = int(index)

    if current_app.config['crawler_main'].container.remove(crawl_id=index):
        return jsonify({"success": True})

    return jsonify({"success": False, "error": "Could not remove"}), 400


@views.route("/api/clear", methods=["GET"])
def api_clear():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    current_app.config['crawler_main'].container.clear()
    return jsonify({"success": True})


@views.route("/get", methods=["GET"])
def get():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    form_text = get_crawling_form("Get JSON information", "/api/get", id)

    return get_html(id=id, body=form_text, title="Get")


@views.route("/api/get", methods=["GET"])
def api_get():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    all_properties = current_app.config['crawler_main'].get_all_properties(request)
    if not all_properties:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Cannot obtain properties for request {}".format(str(request)),
                }
            ),
            400,
        )

    return jsonify(all_properties)


@views.route("/rssify", methods=["GET"])
def rssify_this():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    form_text = get_crawling_form("Get RSS for link", "/rssifyr", id)

    return get_html(id=id, body=form_text, title="Get")


@views.route("/rssifyr", methods=["GET"])
def rssifyr():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    url = request.args.get("url")

    if not url:
        return jsonify({"success": False, "error": "No url provided"}), 400

    all_properties = current_app.config['crawler_main'].get_all_properties(request)
    if all_properties:
        page_url = RemoteUrl(url, all_properties=all_properties)
        properties = page_url.get_properties()
        entries = page_url.get_entries()

    return Response(rssify(url, all_properties), mimetype="application/rss+xml")


@views.route("/contents", methods=["GET"])
def contents():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    form_text = get_crawling_form("Get link contents", "/contentsr", id)

    return get_html(id=id, body=form_text, title="Get")


@views.route("/contentsr", methods=["GET"])
def contentsr():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    url = request.args.get("url")

    if not url:
        return jsonify({"success": False, "error": "No url provided"}), 400

    all_properties = current_app.config['crawler_main'].get_all_properties(request)

    if not all_properties:
        return jsonify({"success": False, "error": "No properties found"}), 400

    page_url = RemoteUrl(url, all_properties=all_properties)
    page_url.responses = {"Default" : RemoteServer.get_response(page_url.all_properties)}

    response = page_url.get_response()
    contents_text = ""
    if response:
        status_code = response.get_status_code()
        content_type = response.get_content_type()
        contents_text = response.get_text()
    else:
        status_code = 600
        content_type = "text/html"

    return Response(contents_text, status=status_code, mimetype=content_type)


@views.route("/scanlinks", methods=["GET"])
def scanlinks():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    form_text = get_crawling_form("Scan for links", "/api/scanlinks", id)

    return get_html(id=id, body=form_text, title="Get")


@views.route("/api/scanlinks", methods=["GET"])
def api_scanlinks():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    url = request.args.get("url")

    if not url:
        return jsonify({"success": False, "error": "No url provided"}), 400

    all_properties = current_app.config['crawler_main'].get_all_properties(request)

    if not all_properties:
        return jsonify({"success": False, "error": "No properties found"}), 400

    page_url = RemoteUrl(url=url, all_properties=all_properties)

    response = page_url.get_response()

    if response:
        parser = ContentLinkParser(url, response.get_text())

        return jsonify({"success": True, "links": list(parser.get_links())})
    return jsonify({"success": False, "error": "No response for link"}), 400


@views.route("/scandomains", methods=["GET"])
def scandomains():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    form_text = get_crawling_form("Scan for domains", "/api/scandomains", id)

    return get_html(id=id, body=form_text, title="Get")


@views.route("/api/scandomains", methods=["GET"])
def api_scandomains():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    url = request.args.get("url")

    if not url:
        return jsonify({"success": False, "error": "No url provided"}), 400

    all_properties = current_app.config['crawler_main'].get_all_properties(request)

    if not all_properties:
        return jsonify({"success": False, "error": "No properties found"}), 400

    page_url = RemoteUrl(url=url, all_properties=all_properties)

    response = page_url.get_response()

    if response:
        parser = ContentLinkParser(url, response.get_text())

        return jsonify({"success": True, "links": list(parser.get_domains())})
    return jsonify({"success": False, "error": "No response for link"}), 400


@views.route("/headers", methods=["GET"])
def headers():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    url = request.args.get("url")

    if not url:
        return jsonify({"success": False, "error": "No url provided"}), 400

    all_properties = current_app.config['crawler_main'].get_all_properties(request, headers=True)

    return jsonify(all_properties)


@views.route("/social", methods=["GET"])
def social():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    url = request.args.get("url")

    if not url:
        form_html = get_link_form("Find social information", "api/social", id)
        return get_html(id=id, body=form_html, title="Social")

    page_url = webtools.Url(url)

    text = "<h1>Social</h1>"

    social_data = page_url.get_social_properties()
    social_dict = social_data.to_dict() if hasattr(social_data, "to_dict") else (social_data or {})
    for social_property, social_value in social_dict.items():
        text += f"<div>{social_property} {social_value}</div>"

    return get_html(id=id, body=text, title="Social")


@views.route("/api/social", methods=["GET"])
def api_social():
    """
    Dynamic, social data.
    Thumbs up, etc.
    """
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    url = request.args.get("url")

    if not url:
        return jsonify({"success": False, "error": "No url provided"}), 400

    properties = current_app.config['crawler_main'].get_social_properties(request, url)

    if properties:
        return jsonify(properties)
    else:
        return jsonify({})


@views.route("/ping", methods=["GET"])
def ping():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    url = request.args.get("url")

    if not url:
        form_html = get_link_form("Find ping information", "api/ping", id)
        return get_html(id=id, body=form_html, title="Social")

    page_url = webtools.Url(url)

    text = "<h1>Ping</h1>"

    text += str(url.ping())

    return get_html(id=id, body=text, title="Social")


@views.route("/api/ping", methods=["GET"])
def api_ping():
    """
    Dynamic, social data.
    Thumbs up, etc.
    """
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    url = request.args.get("url")
    if url:
        page_url = webtools.Url(url)
        response = page_url.ping()

        if response.is_valid():
            return jsonify({"status": True})

        if response.status_code == HTTP_STATUS_CODE_CONNECTION_ERROR:
            return jsonify({"status": False})

    all_properties = current_app.config['crawler_main'].get_all_properties(request, ping=True)
    response = RemoteServer.read_properties_section("Response", all_properties)

    if response:
        status_code = 0
        if "status_code" in response:
            status_code = response["status_code"]

        is_valid = False
        if "is_valid" in response:
            is_valid = response["is_valid"]
        return jsonify({"status": is_valid})

    return jsonify({"status": False})


@views.route("/api/link", methods=["GET"])
def api_link():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    url = request.args.get("url")

    if not url:
        return jsonify({"success": False, "error": "No url provided"}), 400

    page_url = webtools.Url(url)

    properties = {}
    properties["link"] = page_url.url
    properties["link_request"] = page_url.request_url
    properties["link_canonical"] = page_url.get_canonical_url()

    return jsonify(properties)


@views.route("/link", methods=["GET"])
def link():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    url = request.args.get("url")

    if not url:
        form_html = get_link_form("Get link information", "/api/link", id)
        return get_html(id=id, body=form_html, title="Feeds")

    page_url = webtools.Url(url)

    text = "<h1>Feeds</h1>"

    text += '<div>Link: <a href="{}">{}</a></div>'.format(page_url.url, page_url.url)
    text += '<div>Link request: <a href="{}">{}</a></div>'.format(
        page_url.request_url, page_url.request_url
    )
    text += '<div>Link canonical: <a href="{}">{}</a></div>'.format(
        page_url.get_canonical_url(), page_url.get_canonical_url()
    )

    return get_html(id=id, body=text, title="Error")


@views.route("/api/feeds", methods=["GET"])
def api_feeds():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    url = request.args.get("url")

    if not url:
        return jsonify({"success": False, "error": "No url provided"}), 400

    page_url = webtools.Url(url)

    properties = {"feeds": []}

    for feed in page_url.get_feeds():
        properties["feeds"].append(feed)

    return jsonify(properties)


@views.route("/feeds", methods=["GET"])
def feeds():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    url = request.args.get("url")

    if not url:
        form_html = get_link_form("Find feeds information", "api/feeds", id)
        return get_html(id=id, body=form_html, title="Feeds")

    page_url = webtools.Url(url)

    text = "<h1>Feeds</h1>"

    for feed in page_url.get_feeds():
        text += '<div>Feed: <a href="{}">{}</a></div>'.format(feed, feed)

    return get_html(id=id, body=text, title="Error")


@views.route("/api/archives", methods=["GET"])
def api_archives():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    url = request.args.get("url")

    if not url:
        return jsonify({"success": False, "error": "No url provided"}), 400

    page_url = webtools.Url(url)

    properties = {"links": []}

    for archive_link in page_url.get_urls_archive():
        properties["links"].append(archive_link)

    return jsonify(properties)


def display_queue(queue_items):
    text = ""
    for crawl_data in queue_items:
        html_data = get_entry_html("",  crawl_data)
        text += html_data

        crawl_id = crawl_data.crawl_id

        running_text = "No"
        task_runner = current_app.config.get('task_runner')
        if task_runner:
            if task_runner.is_running(crawl_id):
                running_text = "Yes"

        text += f'<div>Running: {running_text}</div>\n'

    return text


def display_history(history_items):
    text = ""
    for crawl_data in reversed(history_items):
        crawl_type = crawl_data.crawl_type
        if crawl_type == CrawlerContainer.CRAWL_TYPE_GET:
            all_properties = crawl_data.data
            entry_text = get_entry_html("", crawl_data)
            text += entry_text
        else:
            text += get_crawl_data("", crawl_data)

    return text


@views.route("/queue", methods=["GET"])
def queue():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    size = current_app.config['crawler_main'].container.get_size()

    text = ""
    text += "<h1>Queue</h1>\n"

    items = current_app.config['crawler_main'].container.get_queued_items()

    if len(items) == 0:
        text += "<div>Nothing in queue yet!</div>"
    else:
        text += display_queue(items)

    return get_html(id=id, body=text, title="Queue")


@views.route("/entry-rules")
def entry_rules():
    id = request.args.get("id")
    configuration = current_app.config['configuration']

    link = request.args.get("link")
    entry_rules = EntryRules.get_object()

    text = ""

    if link:
        rules = entry_rules.get_rules_for(link=link)
        text += f"<h1>Link entry rules</h1>\n"
        text += f"<div>Link: {link}</div>\n"
        for rule in rules:
            text += f"<div>{rule}</div>\n"

    text += f"<h1>Entry rules</h1>\n"
    for rule in entry_rules.get_rules():
        text += f"<div>{rule}</div>\n"

    return get_html(id=id, body=text, title="Entry rules")



@views.route("/about", methods=["GET"])
def about():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    text = """
    <h2>About</h2>
    <div>
    Crawler buddy is a program that allows to obtain Internet pages contents,
    </div>

    <ul>
      <li>Allows to automate the process.</li>
      <li>Provides multiple ways how the internet pages are obtained</li>
      <li>To automate API endpoints need to be used</li>
    </ul>

    <div>
    For details please see <a href="https://github.com/rumca-js/crawler-buddy">GitHub readme</a>
    </div>
    """

    return get_html(id=id, body=text, title="Queue")


def dict_flat_to_html(data):
    html = ""
    for key, value in data.items():
        pair_html = "<strong>{}</strong>: {}".format(key, value)
        html += pair_html + ","

    return html


def dict_to_html(data, indent=0):
    html = ""
    for key, value in data.items():
        if isinstance(value, dict):
            html += (
                "  " * indent
                + f"<h{min(indent+2, 6)}>{key.capitalize()}</h{min(indent+2, 6)}>\n"
            )
            html += dict_to_html(value, indent + 1)
        elif isinstance(value, list):
            html += (
                "  " * indent
                + f"<h{min(indent+2, 6)}>{key.capitalize()}</h{min(indent+2, 6)}>\n"
            )
            html += "  " * indent + "<ul>\n"
            for item in value:
                if isinstance(item, dict):
                    html += "  " * (indent + 1) + "<li>\n"
                    html += dict_flat_to_html(item)
                    html += "  " * (indent + 1) + "</li>\n"
                else:
                    html += "  " * (indent + 1) + f"<li>{item}</li>\n"
            html += "  " * indent + "</ul>\n"
        else:
            html += "  " * indent + f"<p><strong>{key}:</strong> {value}</p>\n"
    return html


@views.route("/system", methods=["GET"])
def system():
    id = request.args.get("id")
    if not current_app.config['configuration'].is_allowed(id):
        return get_html(id=id, body="Cannot access this view", title="Error")

    if not current_app.config['configuration'].is_set("debug"):
        return get_html(id=id, body="Cannot access this view", title="Error")

    text = "<h1>System monitoring</h1>\n"

    info = get_hardware_info()
    info["Processes"] = {
        "Chrome processes" : WebConfig.count_chrom_processes(),
        "XVFB processes" : WebConfig.count_xvfb_processes(),
    }

    text = dict_to_html(info)

    return get_html(id=id, body=text, title="Processes")
