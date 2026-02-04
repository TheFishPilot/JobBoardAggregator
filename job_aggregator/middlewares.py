import random
import time


class RandomUserAgentMiddleware:
    """Middleware to rotate user agents for each request"""
    
    def __init__(self):
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Safari/605.1.15',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        ]
    
    def process_request(self, request, spider):
        request.headers['User-Agent'] = random.choice(self.user_agents)
        return request


class ProxyMiddleware:
    """Middleware for proxy rotation (if needed)"""
    
    def process_request(self, request, spider):
        # This is a placeholder for proxy integration
        # You can integrate with proxy services here
        proxy = getattr(spider, 'proxy', None)
        if proxy:
            request.meta['proxy'] = proxy
        return request


class ErrorHandlingMiddleware:
    """Middleware to handle HTTP errors gracefully"""
    
    def process_response(self, request, response, spider):
        if response.status == 404:
            spider.logger.warning(f'404 error on {request.url}')
            # You can retry or handle 404s here
        elif response.status == 403:
            spider.logger.warning(f'403 Forbidden on {request.url} - possible blocking')
            # You can implement retry with different headers/proxies here
        
        return response


class RateLimitMiddleware:
    """Middleware to respect rate limits"""
    
    def __init__(self):
        self.last_request_time = {}
        self.request_intervals = {
            'indeed.com': 2,  # 2 seconds between requests
            'remoteok.io': 3,  # 3 seconds between requests
            'linkedin.com': 5,  # 5 seconds between requests
        }
    
    def process_request(self, request, spider):
        domain = request.url.split('/')[2]
        if domain in self.request_intervals:
            current_time = time.time()
            last_time = self.last_request_time.get(domain, 0)
            
            time_since_last = current_time - last_time
            if time_since_last < self.request_intervals[domain]:
                delay = self.request_intervals[domain] - time_since_last
                time.sleep(delay)
            
            self.last_request_time[domain] = time.time()
        
        return request