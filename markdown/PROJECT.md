# Project Configuration and Environment

Project metadata, dependencies, build scripts, environment variables, and execution conventions for crawler-buddy.

## Package Identity

- Name: crawler-buddy
- Version: 6.2.11
- License: GPL3
- Authors: Iwan Grozny <renegat@renegat0x0.ddns.net>
- Configuration File: [pyproject.toml](file:///home/hunter/WorkDir/git/crawler-buddy/pyproject.toml)

## Package Dependencies

Dependencies managed through Poetry:

- python: ^3.10
- python-dateutil: ^2.8.2
- yt-dlp: ^2026.10.21
- beautifulsoup4: ^4.15.0
- lxml: ^5.3.0
- pytz: ^2024.2
- psutil: *
- flask: ^3.1.3
- url-cleaner: *
- webtoolkit: ^0.1.86
- sqlalchemy: ^2.0.51
- curl-cffi: ^0.16.2
- requests: ^2.34.2
- selenium: 4.38.0
- selenium-wire: *
- pyvirtualdisplay: ^3.0
- undetected-chromedriver: ^3.5.5
- crawlee: ^1.9.3
- playwright: ^1.62.0
- stealth-requests: ^2.0.6
- httpx: ^0.28.1
- httpmorph: ^0.2.8
- httpcloak: 1.6.11
- scrapy: 2.13.3

Development dependencies:
- black: ^25.9.0

## System Dependencies

Required host utilities (installed via apt):
- wget
- id3v2
- chromium-chromedriver
- xvfb
- nodejs
- npm

## Build and Run Scripts

Commands defined in [Makefile](file:///home/hunter/WorkDir/git/crawler-buddy/Makefile):

- make install: Installs poetry packages and Playwright browser binaries.
- make installsysdeps: Installs system apt packages.
- make server: Clears storage directory and launches server using watchdog.py.
- make cache-server: Runs crawlcache.py pointing to target host and port.
- make reformat: Formats Python files using black.
- make backfiles: Removes *.bak files across the workspace.
- make test: Runs both unit tests and real integration tests.
- make test-unit: Executes tests under tests/unit.
- make test-real: Executes tests under tests/real.
- make test-memory: Executes tests under tests/memory.

Entrypoint scripts:
- [script_server.py](file:///home/hunter/WorkDir/git/crawler-buddy/script_server.py): Main HTTP Flask server with optional multi-process task runner.
- [watchdog.py](file:///home/hunter/WorkDir/git/crawler-buddy/watchdog.py): Process supervisor restarting script_server.py on exit or crash.
- [crawlcache.py](file:///home/hunter/WorkDir/git/crawler-buddy/crawlcache.py): Standalone caching crawler server.
- [crawlerserver.py](file:///home/hunter/WorkDir/git/crawler-buddy/crawlerserver.py): Demonstration CLI runner for ServerCrawler.

CLI Arguments for [script_server.py](file:///home/hunter/WorkDir/git/crawler-buddy/script_server.py) and [commandlineparser.py](file:///home/hunter/WorkDir/git/crawler-buddy/commandlineparser.py):
- -l / --history-length: Maximum number of history records.
- -k / --kill-processes: Kill existing Chrome and Xvfb processes prior to launch.
- -m / --multi-process: Enable multi-process background task runner thread.
- -d / --debug: Run server in debug mode.
- --cert-file / --cert-key: Optional SSL certificate files.

## Environment Variables

- CRAWLER_BUDDY_PORT: Overrides default port 3000 defined in configuration.
- PYTHON_KEYRING_BACKEND: Set to keyring.backends.fail.Keyring if poetry resolution hangs.

## Core Conventions

- Configuration files: Defaults read from [configuration.json](file:///home/hunter/WorkDir/git/crawler-buddy/configuration.json) and browser definitions from [init_browser_setup.json](file:///home/hunter/WorkDir/git/crawler-buddy/init_browser_setup.json) or [init_browser_setup_scripted.json](file:///home/hunter/WorkDir/git/crawler-buddy/init_browser_setup_scripted.json).
- Rules: Domain-specific routing and blocking configured in [entry_rules.json](file:///home/hunter/WorkDir/git/crawler-buddy/entry_rules.json).
- Metadata response format: Uniform JSON dictionary containing Properties, Streams, Response, Headers, and Entries sections.
- Encoding: Binary data and hashes in responses are base64 encoded.
- Process isolation: Virtual display (Xvfb) managed via pyvirtualdisplay for headless browser execution.
