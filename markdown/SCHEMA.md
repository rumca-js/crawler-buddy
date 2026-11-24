# Database Schema and Shared Models

Database models, storage mechanism, and shared Python data structures used by crawler-buddy.

## Storage Engine

- Database: SQLite
- Default File: crawlhistory.db (configured via Configuration or constructor parameter)
- Concurrency Mode: WAL (Write-Ahead Logging) enabled on connect via PRAGMA journal_mode=WAL
- ORM: SQLAlchemy declarative Base
- Implementation File: [crawlercontaineralchemy.py](file:///home/hunter/WorkDir/git/crawler-buddy/src/crawlercontaineralchemy.py)

## ORM Models

### CrawlHistoryJson

Represents an individual crawling request and its completed JSON payload, stored in table crawl_history.

Definition Location:
- [src/crawlercontaineralchemy.py](file:///home/hunter/WorkDir/git/crawler-buddy/src/crawlercontaineralchemy.py#L15-L46)

Table: crawl_history

Columns:
- crawl_id: Integer, Primary Key, autoincrementing unique identifier for each crawl task.
- crawl_type: Integer, numeric identifier categorizing the crawl operation type.
- request: JSON, required (nullable=False), serialized PageRequestObject dictionary storing request parameters, target URL, crawler choice, headers, and execution flags.
- data: JSON, optional (nullable=True), serialized list of property dictionaries representing the structured response returned by crawlers. Set to None while task is queued or in progress.
- timestamp: DateTime with timezone, defaults to current time (func.now()), updated when response data is stored.
- timestamp_created: DateTime with timezone, defaults to current time (func.now()), denotes creation time of request.

Model Methods:
- get_url(): Deserializes request JSON and extracts the target URL string.
- get_request(): Deserializes request JSON into a PageRequestObject instance.
- is_response(): Returns boolean indicating whether data is populated (task finished).
- is_expired(): Returns boolean indicating if record passed retention TTL.
- get_time_diff(): Calculates timedelta between current time and record timestamp.

## Container Management and Retention

Managed by CrawlerContainerAlchemy class:
- Retention TTL: time_cache_m (default 10 minutes). Expired finished entries are cleaned up periodically.
- Capacity Limit: records_size (default 200 to 500 entries). When capacity is exceeded, oldest completed records are pruned.
- Thread Safety: Mutex lock protects writes and concurrent session operations.

## Shared Data Structures

Shared data structures utilized across crawler-buddy layers from webtoolkit and local modules:

- PageRequestObject:
  - Encapsulates target URL, crawler_name, handler_name, timeout_s, delay_s, ssl_verify, bytes_limit, accept_types, headers, and custom settings dict.
  - Serialization: request_to_json() / json_to_request() from webtoolkit.

- PageResponseObject / Properties Structure:
  - Properties: General page metadata (title, description, thumbnail, language, date_published, feed_url).
  - Streams: Secondary data streams such as raw yt-dlp JSON or dislike metrics.
  - Response: HTTP status_code, content_type, content_length, headers, execution time, and error list.
  - Headers: Key-value response header mappings.
  - Entries: Subordinate elements, such as RSS/Atom feed items or media entries.
  - Serialization: json_to_response() from webtoolkit.
