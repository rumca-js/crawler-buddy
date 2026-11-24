# User Interface and Views

Presentation layer, server-rendered HTML views, form components, and stylesheets.

## UI Architecture

crawler-buddy implements a server-rendered web interface using Python Flask. Views construct semantic HTML directly, styled via an external stylesheet and rendered with dynamic status color badges.

- View Routes File: [server_views.py](file:///home/hunter/WorkDir/git/crawler-buddy/src/server_views.py)
- HTML Component Generators: [views.py](file:///home/hunter/WorkDir/git/crawler-buddy/src/views.py)
- Main Stylesheet: [css.css](file:///home/hunter/WorkDir/git/crawler-buddy/static/css.css)

## Pages and Dashboards

### Main Dashboard (GET /)

- Overview dashboard presenting server status, uptime, total processed crawl items, and current queue count.
- Provides top navigation bar linking to all major tool forms and diagnostic views.

### Diagnostic Views

- System Information (GET /system): Displays host operating system, memory usage, CPU cores, load averages, and disk metrics via psutil.
- Memory Diagnostics (GET /memory): Displays Python heap memory statistics and tracemalloc allocation snapshots.
- Crawler Details (GET /info): Summarizes enabled crawler engines, active browser drivers, and available page handler classes.
- Queue Status (GET /queue): Real-time view of currently queued, executing, and recently finished tasks.
- Crawl History (GET /history): Chronological listing of completed crawls with HTTP response code badges, timestamps, elapsed times, and links to full response records.
- Debug Panel (GET /debug): Detailed diagnostics of internal data structures, configuration flags, and active execution logs.
- Routing Rules (GET /entry-rules): Visual list of configured URL patterns, routing targets, and blocked domains defined in entry_rules.json.
- About Page (GET /about): Application version, author information, license terms, and external repository links.

## Interactive Forms

Each form allows direct manual submission of crawling requests with dropdown selectors:

- Crawl Submission (GET /get): Form to crawl a specific URL. Provides dropdowns for available crawlers (e.g. CurlCffiCrawler, RequestsCrawler, SeleniumChromeHeadless) and handlers, with timeout and delay controls.
- History Search (GET /find): Form to search for previously crawled records by URL.
- Host Ping (GET /ping): Tool to check network reachability and HTTP status of a target address.
- Raw Content (GET /contents and GET /contentsr): View and form for retrieving unparsed body HTML or binary content.
- RSS Generator (GET /rssify and GET /rssifyr): Converts page metadata into an RSS/Atom XML feed.
- HTTP Headers (GET /headers): Inspects raw request and response headers.
- Social Metadata (GET /social): Queries video/social engagement metrics (likes, views, channels).
- Link Inspector (GET /link): Explores canonical links and page relationships.
- Feed Finder (GET /feeds): Scans target site for linked RSS/Atom feeds.
- Outbound Links Scanner (GET /scanlinks): Scans and lists links extracted from the target page.
- Domains Scanner (GET /scandomains): Scans and extracts unique target domain names.

## UI Components and Styling

Defined in [src/views.py](file:///home/hunter/WorkDir/git/crawler-buddy/src/views.py):

- Form Select Widgets: get_select_widget() and list_to_options() dynamically generate HTML select elements populated with available crawler classes and page handler types.
- Status Code Badges: status2color() maps HTTP status codes to visual indicator colors (green for 2xx valid, red for errors, orange for redirects/unexpected codes).
- Log Level Highlighting: level2color() assigns distinct colors to WARNING, ERROR, and NOTIFY message levels.

Static Assets:
- CSS Rules: [static/css.css](file:///home/hunter/WorkDir/git/crawler-buddy/static/css.css) provides clean layout styling for navigation bars, forms, code blocks, tables, and badge indicators.
- Graphic Assets: [images/](file:///home/hunter/WorkDir/git/crawler-buddy/images/) contains logo and banner artwork.
- Interface Previews: [screenshots/](file:///home/hunter/WorkDir/git/crawler-buddy/screenshots/) contains reference captures of Crawlers View, History View, and Debug View.
