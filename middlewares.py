import random
from fake_useragent import UserAgent
from scrapy import signals
from scrapy.downloadermiddlewares.useragent import UserAgentMiddleware


class RotateUserAgentMiddleware(UserAgentMiddleware):
    """Rotate user agents to avoid detection"""
    
    def __init__(self, user_agent=''):
        self.user_agent = user_agent
        self.ua = UserAgent()
    
    def process_request(self, request, spider):
        ua = self.ua.random
        request.headers['User-Agent'] = ua
        return None


class AntiBotMiddleware:
    """Middleware to add anti-bot evasion headers"""
    
    @classmethod
    def from_crawler(cls, crawler):
        return cls()
    
    def process_request(self, request, spider):
        # Add headers to mimic real browser
        request.headers['Accept'] = 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8'
        request.headers['Accept-Language'] = 'en-US,en;q=0.9'
        request.headers['Accept-Encoding'] = 'gzip, deflate, br'
        request.headers['Connection'] = 'keep-alive'
        request.headers['Upgrade-Insecure-Requests'] = '1'
        request.headers['Sec-Fetch-Dest'] = 'document'
        request.headers['Sec-Fetch-Mode'] = 'navigate'
        request.headers['Sec-Fetch-Site'] = 'none'
        request.headers['Cache-Control'] = 'max-age=0'
        return None


class DelayMiddleware:
    """Add random delays between requests"""
    
    def __init__(self, delay=2):
        self.delay = delay
    
    @classmethod
    def from_crawler(cls, crawler):
        delay = crawler.settings.getfloat('DOWNLOAD_DELAY', 2)
        return cls(delay=delay)
    
    def process_request(self, request, spider):
        import time
        time.sleep(random.uniform(0.5, self.delay))
        return None

