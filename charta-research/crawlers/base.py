"""Base crawler abstract class."""

import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

import requests
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from config.settings import get_settings
from utils.rate_limiter import RateLimiter

logger = logging.getLogger(__name__)
settings = get_settings()


class BaseCrawler(ABC):
    """Abstract base class for crawlers."""

    def __init__(self, source_name: str):
        """
        Initialize base crawler.

        Args:
            source_name: Name of the data source (e.g., 'aga', 'austlii')
        """
        self.source_name = source_name
        self.rate_limiter = RateLimiter(rate=settings.crawler_rate_limit)
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.5",
                "Accept-Encoding": "gzip, deflate",  # Remove 'br' to avoid Brotli compression issues
                "Connection": "keep-alive",
                "Upgrade-Insecure-Requests": "1",
            }
        )

    @retry(
        retry=retry_if_exception_type((requests.RequestException, ConnectionError)),
        stop=stop_after_attempt(settings.crawler_retry_attempts),
        wait=wait_exponential(multiplier=1, min=settings.crawler_retry_delay, max=60),
    )
    def fetch_url(self, url: str) -> requests.Response:
        """
        Fetch URL with rate limiting and retry logic.

        Args:
            url: URL to fetch

        Returns:
            Response object

        Raises:
            requests.RequestException: If request fails after retries
        """
        self.rate_limiter.wait()
        logger.debug(f"Fetching URL: {url}")

        try:
            # Use shorter timeout for initial connection, longer for read
            # Ensure automatic decompression is enabled
            response = self.session.get(
                url,
                timeout=(10, settings.crawler_timeout),  # (connect timeout, read timeout)
                allow_redirects=True,
            )
            response.raise_for_status()
            # Ensure content is decompressed - requests should do this automatically,
            # but force it by accessing response.text which triggers decompression
            _ = response.text
            return response
        except requests.RequestException as e:
            logger.error(f"Error fetching {url}: {e}")
            raise

    @abstractmethod
    def crawl(self) -> None:
        """Main crawl method - must be implemented by subclasses."""
        pass

    @abstractmethod
    def parse(self, html: str, url: str) -> Dict[str, Any]:
        """
        Parse page content - must be implemented by subclasses.

        Args:
            html: HTML content
            url: Source URL

        Returns:
            Parsed data dictionary
        """
        pass

    @abstractmethod
    def extract(self, parsed_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract structured data - must be implemented by subclasses.

        Args:
            parsed_data: Parsed data dictionary

        Returns:
            Structured data dictionary
        """
        pass

    @abstractmethod
    def store(self, data: Dict[str, Any]) -> None:
        """
        Store data in database - must be implemented by subclasses.

        Args:
            data: Structured data dictionary
        """
        pass
