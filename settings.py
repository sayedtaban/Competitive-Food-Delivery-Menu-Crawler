# Scrapy settings for food_delivery_crawler project

BOT_NAME = 'food_delivery_crawler'

SPIDER_MODULES = ['food_delivery_crawler.spiders']
NEWSPIDER_MODULE = 'food_delivery_crawler.spiders'

# Obey robots.txt rules
ROBOTSTXT_OBEY = False

# Configure delays for requests
DOWNLOAD_DELAY = 2
RANDOMIZE_DOWNLOAD_DELAY = 0.5

# Enable Playwright
DOWNLOAD_HANDLERS = {
    "http": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
    "https": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
}

# Playwright settings
PLAYWRIGHT_BROWSER_TYPE = "chromium"
PLAYWRIGHT_LAUNCH_OPTIONS = {
    "headless": True,
    "args": [
        "--disable-blink-features=AutomationControlled",
        "--disable-dev-shm-usage",
        "--no-sandbox",
        "--disable-setuid-sandbox",
    ]
}

# User agent rotation
USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'

# Enable and configure the AutoThrottle extension
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 1
AUTOTHROTTLE_MAX_DELAY = 10
AUTOTHROTTLE_TARGET_CONCURRENCY = 2.0
AUTOTHROTTLE_DEBUG = False

# Configure pipelines
ITEM_PIPELINES = {
    'food_delivery_crawler.pipelines.ValidationPipeline': 300,
    'food_delivery_crawler.pipelines.BigQueryPipeline': 400,
}

# Configure middlewares
DOWNLOADER_MIDDLEWARES = {
    'food_delivery_crawler.middlewares.RotateUserAgentMiddleware': 400,
    'food_delivery_crawler.middlewares.AntiBotMiddleware': 500,
    'food_delivery_crawler.middlewares.DelayMiddleware': 600,
}

# Enable cookies
COOKIES_ENABLED = True

# Enable and configure HTTP caching
HTTPCACHE_ENABLED = True
HTTPCACHE_EXPIRATION_SECS = 3600

# Logging
LOG_LEVEL = 'INFO'

# BigQuery settings (set via environment variables)
BIGQUERY_PROJECT_ID = None
BIGQUERY_DATASET_ID = 'food_delivery_data'
BIGQUERY_TABLE_ID = 'menu_data'

# Retry settings
RETRY_ENABLED = True
RETRY_TIMES = 3
RETRY_HTTP_CODES = [500, 502, 503, 504, 408, 429]

# Concurrent requests
CONCURRENT_REQUESTS = 16
CONCURRENT_REQUESTS_PER_DOMAIN = 8

