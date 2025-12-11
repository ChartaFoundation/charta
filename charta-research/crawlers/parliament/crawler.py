"""Parliament crawler (placeholder for future implementation)."""

from crawlers.base import BaseCrawler


class ParliamentCrawler(BaseCrawler):
    """Crawler for Australian Parliament website (to be implemented)."""

    def __init__(self):
        """Initialize Parliament crawler."""
        super().__init__(source_name="parliament")

    def crawl(self) -> None:
        """Main crawl method - to be implemented."""
        raise NotImplementedError("Parliament crawler not yet implemented")

    def parse(self, html: str, url: str) -> dict:
        """Parse page content - to be implemented."""
        raise NotImplementedError("Parliament crawler not yet implemented")

    def extract(self, parsed_data: dict) -> dict:
        """Extract structured data - to be implemented."""
        raise NotImplementedError("Parliament crawler not yet implemented")

    def store(self, data: dict) -> None:
        """Store data in database - to be implemented."""
        raise NotImplementedError("Parliament crawler not yet implemented")
