# Endpoints and Routes

Flask HTTP routes, form views, and API handlers exposed by crawler-buddy.

Blueprint: views
Implementation File: [server_views.py](file:///home/hunter/WorkDir/git/crawler-buddy/src/server_views.py)

## API Endpoints (JSON)

### GET /api/get

Executes a crawl against a requested target URL or returns cached crawl results.

Parameters (Query String):
- url: string, required. Target URL to crawl.
- crawler_name: string, optional. Desired crawler backend (e.g. CurlCffiCrawler, RequestsCrawler).
- handler_name: string, optional. Specific page handler class to process URL content.
- timeout_s: integer, optional. Timeout limit in seconds.
- delay_s: integer, optional. Post-load delay in seconds.
- ssl_verify: boolean, optional. Validate SSL certificates.
- bytes_limit: integer, optional. Maximum allowed response size.
- accept_types: string, optional. Content types accepted (defaults to all).
- no_cache: boolean, optional. When true, bypasses container cache.
- no_body: boolean, optional. When true, omits payload body.
- sync: boolean, optional. Synchronous retrieval.

Response:
- JSON structure with Properties, Streams, Response, Headers, and Entries.

### GET /api/find

Retrieves the most recent crawl record for a given URL without executing a new crawl.

Parameters (Query String):
- url: string, required.

Response:
- JSON representation of cached crawl result or 404/empty response if not found.

### GET /api/info

Provides runtime diagnostics and configuration details.

Response:
- JSON dictionary containing uptime, memory stats, available crawlers, handlers, queue size, and system details.

### GET /api/ping

Checks network responsiveness and returns health status.

Parameters (Query String):
- url: string, optional. Target URL to verify reachability.

Response:
- JSON object indicating ping success, status code, and latency.

### GET /api/history

Retrieves recorded crawl history entries.

Response:
- JSON list containing serialized crawl history records.

### GET /api/clear

Clears all stored crawl history records from the container.

Response:
- JSON confirmation status.

### GET /api/remove

Removes a specific crawl record by ID or URL.

Parameters (Query String):
- crawl_id: integer, optional.
- url: string, optional.

Response:
- JSON confirmation status.

### GET /api/feeds

Discovers RSS/Atom feeds associated with the given URL.

Parameters (Query String):
- url: string, required.

Response:
- JSON list of discovered feed URLs and metadata.

### GET /api/link

Retrieves canonical, alternate, and related link references from the target URL.

Parameters (Query String):
- url: string, required.

Response:
- JSON structure containing canonical link, shortlinks, and associated metadata.

### GET /api/social

Retrieves social media metrics (view counts, likes, thumbnails, channel references).

Parameters (Query String):
- url: string, required.

Response:
- JSON object containing platform-specific engagement and media metrics.

### GET /api/scanlinks

Extracts outbound links embedded within the target page.

Parameters (Query String):
- url: string, required.

Response:
- JSON list of parsed URL strings.

### GET /api/scandomains

Extracts unique external domains referenced by the target page.

Parameters (Query String):
- url: string, required.

Response:
- JSON list of domain strings.

### GET /api/archives

Looks up archival snapshots (such as Wayback Machine) for the target URL.

Parameters (Query String):
- url: string, required.

Response:
- JSON dictionary of snapshot links and availability timestamps.

### POST /set

Dynamically updates runtime server configuration flags.

Body:
- JSON dictionary with configuration keys to update (e.g. debug, time_cache_minutes, max_history_records).

Response:
- JSON confirmation of updated values.

## HTML Views and UI Forms

### Navigation and Status Views

- GET /: Index dashboard showing overview, statistics, quick links to tools, and server state.
- GET /info: Displays table-free formatted diagnostic info, available crawlers, and handler classes.
- GET /memory: Memory profiling view showing tracemalloc allocations and process memory usage.
- GET /system: Hardware, OS, disk, and CPU usage details via psutil and platform helpers.
- GET /debug: Debug view for inspecting active requests, internal state, and error logs.
- GET /queue: View displaying current crawling queue and background execution status.
- GET /history: Historical table of crawls with status indicators, timings, and links to details.
- GET /entry-rules: Visualization of URL routing rules defined in entry_rules.json.
- GET /about: Server version, dependencies, credits, and links.

### Interaction and Form Views

- GET /get: Interactive HTML form to submit crawl requests to /api/get.
- GET /find: Form to search crawl history by URL.
- GET /ping: Form to check connectivity and status of a remote URL.
- GET /contents: Form to request raw content retrieval.
- GET /contentsr: Raw content output view for requested URL.
- GET /rssify: Form to convert web page or channel into RSS feed.
- GET /rssifyr: Raw RSS output view generated from URL.
- GET /headers: View showing request and response HTTP headers for a given URL.
- GET /social: Form to query social metrics for video and media links.
- GET /link: Form to inspect canonical links and relations.
- GET /feeds: Form to detect RSS/Atom feeds for a target URL.
- GET /scanlinks: Form to scan outbound hyperlinks.
- GET /scandomains: Form to scan unique target domains.
