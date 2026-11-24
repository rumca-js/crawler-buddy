# Backend Architecture and Service Layer

Core services, execution workers, crawler drivers, handlers, and process management.

## Application Lifecycle and Server Initialization

### Server Factory

- Implementation File: [server_init.py](file:///home/hunter/WorkDir/git/crawler-buddy/src/server_init.py)
- Factory Function: create_app()
- Responsibilities:
  - Initializes Flask application instance.
  - Instantiates Configuration singleton.
  - Selects and attaches storage container: CrawlerContainerAlchemy (default SQLite) or CrawlerContainer (in-memory).
  - Initializes main Crawler orchestrator.
  - Registers views blueprint from [server_views.py](file:///home/hunter/WorkDir/git/crawler-buddy/src/server_views.py).
  - Sets up static assets mapping for styles and scripts.

### Process Supervisor and Runner

- Supervisor: [watchdog.py](file:///home/hunter/WorkDir/git/crawler-buddy/watchdog.py)
  - Monitors the server process and automatically restarts script_server.py upon exit or abnormal termination.
- Main Entrypoint: [script_server.py](file:///home/hunter/WorkDir/git/crawler-buddy/script_server.py)
  - Parses command-line flags using [commandlineparser.py](file:///home/hunter/WorkDir/git/crawler-buddy/commandlineparser.py).
  - Manages display environments via WebConfig.start_display() and WebConfig.stop_display() using pyvirtualdisplay.
  - Optionally spawns background thread pool worker if multi-process mode is requested.
  - Cleans up stale storage directories and leftover Chrome or Xvfb zombie processes.

## Core Services

### Task Runner (Concurrent Worker Engine)

- Implementation File: [taskrunner.py](file:///home/hunter/WorkDir/git/crawler-buddy/src/taskrunner.py)
- Class: TaskRunner
- Responsibilities:
  - Runs in dedicated background thread started by start_runner_thread().
  - Maintains ThreadPoolExecutor with configurable max_workers (default: 5).
  - Continuously polls shared CrawlerContainer for pending crawl requests.
  - Checks host memory thresholds (default: 70 percent limit) before dispatching new tasks to avoid memory exhaustion.
  - Executes crawl tasks via crawler_builder and registers completion callbacks to update container records.

### Crawler Orchestrator

- Implementation File: [crawler.py](file:///home/hunter/WorkDir/git/crawler-buddy/src/crawler.py)
- Classes and Functions:
  - crawler_builder(container, crawl_item): Instantiates the appropriate crawler runner (e.g. CrawlerTypeGet) based on request configuration.
  - CrawlerTypeGet: Dispatches target URL through webtools.Url, attaches request metadata, executes crawl via resolved driver, handles exceptions, and packages uniform JSON response structures.

### Storage Containers

- Persistent Container: [crawlercontaineralchemy.py](file:///home/hunter/WorkDir/git/crawler-buddy/src/crawlercontaineralchemy.py)
  - SQLite backend using SQLAlchemy with Write-Ahead Logging (WAL).
  - Enforces FIFO record limit and TTL-based expiration.
- In-Memory Container: [crawlercontainer.py](file:///home/hunter/WorkDir/git/crawler-buddy/src/crawlercontainer.py)
  - In-memory deque maintaining active queue and finished crawl history with thread locks.

### Configuration and Rules Engine

- Configuration: [configuration.py](file:///home/hunter/WorkDir/git/crawler-buddy/src/configuration.py)
  - Singleton managing global settings from [configuration.json](file:///home/hunter/WorkDir/git/crawler-buddy/configuration.json), environment overrides, and version parsing from [pyproject.toml](file:///home/hunter/WorkDir/git/crawler-buddy/pyproject.toml).
- Entry Rules: [entryrules.py](file:///home/hunter/WorkDir/git/crawler-buddy/src/entryrules.py)
  - Evaluates target URLs against regex rules in [entry_rules.json](file:///home/hunter/WorkDir/git/crawler-buddy/entry_rules.json).
  - Automatically routes matching domains to specialized browsers (e.g. SeleniumChromeFull for Cloudflare/bot-protected sites, HttpMorphCrawler for Reddit) or blocks denied patterns.

## Webtools Layer and Crawler Backends

Directory: [src/webtools/](file:///home/hunter/WorkDir/git/crawler-buddy/src/webtools/)

### Environment and Process Control

- [webconfig.py](file:///home/hunter/WorkDir/git/crawler-buddy/src/webtools/webconfig.py): WebConfig handles display lifecycle (Xvfb), SSL warning suppression, and process tracking (counting and killing orphan Chrome/Chromium and Xvfb processes).
- [requestbuilder.py](file:///home/hunter/WorkDir/git/crawler-buddy/src/webtools/requestbuilder.py): Standardizes request headers, cookies, timeout, and crawl parameters into PageRequestObject.
- [url.py](file:///home/hunter/WorkDir/git/crawler-buddy/src/webtools/url.py): URL routing and domain abstraction binding URLs to matching handlers.

### Crawler Implementations

Location: [src/webtools/crawlers/](file:///home/hunter/WorkDir/git/crawler-buddy/src/webtools/crawlers/)

- curlcffi.py: CurlCffiCrawler using curl-cffi for fast TLS fingerprint impersonation.
- seleniumbased.py: Selenium-based drivers including SeleniumChromeHeadless, SeleniumChromeFull, and SeleniumUndetected.
- httpx.py: HttpxCrawler utilizing HTTPX client with HTTP/2 support.
- httpmorph.py: HttpMorphCrawler for signature-morphing HTTP requests.
- httpcloak.py: HttpCloakCrawler for browser header and TLS cloaking.
- stealth.py: StealthRequestsCrawler combining Python requests with stealth headers.
- scriptcrawler.py: ScriptCrawler executing isolated crawling scripts as external subprocesses.
- botasaurus.py: BotasaurusCrawler wrapper for anti-detect automation.
- ytdlp.py: YtDlpCrawler invoking yt-dlp binary for rich media extraction.

### Specialized Domain Handlers

Location: [src/webtools/handlers/](file:///home/hunter/WorkDir/git/crawler-buddy/src/webtools/handlers/)

- handlervideoyoutube.py: Specialized parser for YouTube video links, extracting descriptions, dislike counters, subtitles, and yt-dlp metadata streams.
- handlerchannelyoutube.py: Specialized parser for YouTube channel URLs, discovering feed URLs and channel identity metadata.

## Utility and Wrapper Modules

Directory: [utils/](file:///home/hunter/WorkDir/git/crawler-buddy/utils/)

- logger.py: Unified logging with timestamped formatters and permanent file logs.
- systemmonitoring.py: System inspection measuring CPU, RAM, disk usage, and open file handles using psutil.
- memorychecker.py: Tracemalloc memory leak detection and snapshot comparisons.
- programwrappers/: Subprocess wrappers for system media tools:
  - ytdlp.py: Invokes yt-dlp CLI for audio/video extraction.
  - ffmpeg.py: Media conversion and thumbnail extraction.
  - vlc.py: Media playback control.
  - wget.py: Resilient file downloading.
  - id3v2.py: Audio tag reading and writing.
