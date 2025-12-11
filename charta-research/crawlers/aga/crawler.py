"""AGA crawler implementation."""

import logging
from typing import Dict, List, Optional
from urllib.parse import urlencode

from config.settings import get_settings
from crawlers.base import BaseCrawler
from crawlers.aga.extractors import AGAExtractor
from crawlers.aga.parsers import AGAParser
from storage.repository import Repository

logger = logging.getLogger(__name__)
settings = get_settings()


class AGACrawler(BaseCrawler):
    """Crawler for Australian Government Architecture (AGA) website."""

    # Entity type filters for search
    ENTITY_TYPE_FILTERS = {
        "domain": "domain_facet:280",
        "capability": "capability:71",
        "policy": "policies:75",
        "standard": "standards:77",
        "design": "designs:73",
        "strategy": "strategies",  # May need adjustment
    }

    def __init__(self):
        """Initialize AGA crawler."""
        super().__init__(source_name="aga")
        self.parser = AGAParser(base_url=settings.aga_base_url)
        self.extractor = AGAExtractor()
        self.repository = None

    def crawl(self, entity_type: Optional[str] = None) -> None:
        """
        Main crawl method.

        Args:
            entity_type: Optional entity type to crawl (domain, capability, policy, etc.)
                        If None, crawls all types
        """
        logger.info(f"Starting AGA crawl (entity_type={entity_type or 'all'})")

        # Initialize discovered related entities tracker
        self._discovered_related = {
            "policy": [],
            "standard": [],
            "design": [],
            "strategy": [],
        }

        with Repository() as repo:
            self.repository = repo

            if entity_type:
                self._crawl_entity_type(entity_type)
            else:
                # Crawl all entity types
                for etype in self.ENTITY_TYPE_FILTERS.keys():
                    self._crawl_entity_type(etype)

            # Crawl discovered related entities (policies, standards, designs, strategies)
            for rel_type, urls in self._discovered_related.items():
                if urls:
                    logger.info(f"Crawling {len(urls)} discovered {rel_type} entities from relationships...")
                    for rel_url in urls:
                        try:
                            logger.info(f"Crawling discovered {rel_type}: {rel_url}")
                            response = self.fetch_url(rel_url)
                            html = response.text
                            parsed_data = self.parse(html, rel_url)
                            entity_data = self.extract(parsed_data, response.headers)
                            self.store(entity_data)
                            self.repository.log_crawl(self.source_name, rel_url, "success")
                        except Exception as e:
                            logger.warning(f"Error crawling discovered {rel_type} {rel_url}: {e}")
                            try:
                                self.repository.log_crawl(self.source_name, rel_url, "error", str(e))
                            except Exception:
                                pass
                            continue

        # Crawl discovered related entities (policies, standards, designs, strategies)
        if hasattr(self, "_discovered_related"):
            for rel_type, urls in self._discovered_related.items():
                if urls:
                    logger.info(f"Crawling {len(urls)} discovered {rel_type} entities from relationships...")
                    for rel_url in urls:
                        try:
                            logger.info(f"Crawling discovered {rel_type}: {rel_url}")
                            response = self.fetch_url(rel_url)
                            html = response.text
                            parsed_data = self.parse(html, rel_url)
                            entity_data = self.extract(parsed_data, response.headers)
                            self.store(entity_data)
                            self.repository.log_crawl(self.source_name, rel_url, "success")
                        except Exception as e:
                            logger.warning(f"Error crawling discovered {rel_type} {rel_url}: {e}")
                            try:
                                self.repository.log_crawl(self.source_name, rel_url, "error", str(e))
                            except Exception:
                                pass
                            continue

        logger.info("AGA crawl completed")

    def _crawl_entity_type(self, entity_type: str) -> None:
        """
        Crawl a specific entity type.

        Args:
            entity_type: Entity type to crawl
        """
        logger.info(f"Crawling entity type: {entity_type}")

        # Get all entity URLs for this type
        entity_urls = self._discover_entity_urls(entity_type)
        logger.info(f"Found {len(entity_urls)} {entity_type} entities")

        # Crawl each entity
        for i, entity_info in enumerate(entity_urls, 1):
            url = entity_info["url"]
            logger.info(f"Crawling {entity_type} {i}/{len(entity_urls)}: {url}")

            try:
                # Fetch page
                response = self.fetch_url(url)
                html = response.text

                # Parse page
                parsed_data = self.parse(html, url)

                # Extract structured data (pass response headers for change detection)
                entity_data = self.extract(parsed_data, response.headers)

                # Store entity
                self.store(entity_data)

                # Discover related entities from relationship URLs
                relationship_urls = parsed_data.get("relationship_urls", {})
                for rel_type, rel_list in relationship_urls.items():
                    if rel_list:
                        # Map relationship type to entity type
                        type_mapping = {
                            "policies": "policy",
                            "standards": "standard",
                            "designs": "design",
                            "strategies": "strategy",
                        }
                        entity_type_key = type_mapping.get(rel_type)
                        if entity_type_key:
                            for rel_info in rel_list:
                                rel_url = rel_info.get("url")
                                if rel_url and rel_url not in self._discovered_related[entity_type_key]:
                                    self._discovered_related[entity_type_key].append(rel_url)

                # Log success
                self.repository.log_crawl(self.source_name, url, "success")

            except Exception as e:
                logger.error(f"Error crawling {url}: {e}")
                import traceback
                logger.debug(traceback.format_exc())
                try:
                    self.repository.log_crawl(self.source_name, url, "error", str(e))
                except Exception:
                    pass
                # Continue with next entity (session will handle rollback on error)

    def _discover_entity_urls(self, entity_type: str) -> List[Dict[str, str]]:
        """
        Discover entity URLs by parsing homepage (primary) or searching (fallback).

        Args:
            entity_type: Entity type to search for

        Returns:
            List of entity URL dictionaries
        """
        # Try homepage discovery first (faster and more reliable)
        try:
            logger.info(f"Discovering {entity_type} entities from homepage...")
            response = self.fetch_url(settings.aga_base_url)
            html = response.text
            entities_by_type = self.parser.parse_homepage(html)
            
            if entity_type in entities_by_type and entities_by_type[entity_type]:
                entities = entities_by_type[entity_type]
                logger.info(f"Found {len(entities)} {entity_type} entities from homepage")
                return entities
            else:
                logger.warning(f"No {entity_type} entities found on homepage, trying search...")
        except Exception as e:
            logger.warning(f"Homepage discovery failed: {e}, trying search...")
            import traceback
            logger.debug(traceback.format_exc())

        # Fallback to search method (may timeout)
        all_entities = []
        page = 0
        has_more = True
        max_pages = 10  # Reduced limit since search is slow

        while has_more and page < max_pages:
            # Build search URL with filter
            filter_value = self.ENTITY_TYPE_FILTERS.get(entity_type)
            if not filter_value:
                logger.warning(f"No filter found for entity type: {entity_type}")
                break

            # Try simpler search URL format
            if entity_type == "domain":
                search_url = f"{settings.aga_base_url}/search?global[0]=domain_facet%3A280&page={page}"
            elif entity_type == "capability":
                search_url = f"{settings.aga_base_url}/search?global[0]=capability%3A71&page={page}"
            elif entity_type == "policy":
                search_url = f"{settings.aga_base_url}/search?global[0]=policies%3A75&page={page}"
            elif entity_type == "standard":
                search_url = f"{settings.aga_base_url}/search?global[0]=standards%3A77&page={page}"
            elif entity_type == "design":
                search_url = f"{settings.aga_base_url}/search?global[0]=designs%3A73&page={page}"
            elif entity_type == "strategy":
                search_url = f"{settings.aga_base_url}/search?global[0]=strategies&page={page}"
            else:
                search_url = f"{settings.aga_search_url}?page={page}"

            try:
                logger.debug(f"Fetching search page {page} for {entity_type}: {search_url}")
                response = self.fetch_url(search_url)
                html = response.text

                # Parse search results
                entities = self.parser.parse_search_page(html)

                if not entities:
                    logger.debug(f"No entities found on page {page}, stopping")
                    has_more = False
                else:
                    logger.debug(f"Found {len(entities)} entities on page {page}")
                    all_entities.extend(entities)
                    page += 1

                    # Check if there are more pages - look for pagination
                    if "Next page" not in html and f'page={page}' not in html:
                        has_more = False

            except Exception as e:
                logger.error(f"Error discovering entities for {entity_type} on page {page}: {e}")
                has_more = False

        # Deduplicate by URL
        seen = set()
        unique_entities = []
        for entity in all_entities:
            if entity["url"] not in seen:
                seen.add(entity["url"])
                unique_entities.append(entity)

        logger.info(f"Discovered {len(unique_entities)} unique {entity_type} entities")
        return unique_entities

    def _construct_url_from_uid(self, uid: str, entity_type: str) -> Optional[str]:
        """
        Construct URL from UID by finding links to the entity on capability pages.

        Args:
            uid: Entity UID (e.g., POL10, DES15)
            entity_type: Entity type (policy, standard, design, strategy)

        Returns:
            Constructed URL or None if cannot determine
        """
        if not uid:
            return None

        # Instead of searching, we'll extract URLs from relationship links
        # when we parse capability pages. For now, return None and let
        # the relationship extraction handle finding the URLs.
        # The relationships already contain UIDs, we just need to find their URLs
        # by following links on the pages where they're referenced.
        return None

    def parse(self, html: str, url: str) -> Dict:
        """
        Parse page content.

        Args:
            html: HTML content
            url: Source URL

        Returns:
            Parsed data dictionary
        """
        return self.parser.parse_entity_page(html, url)

    def extract(self, parsed_data: Dict, response_headers: Optional[Dict] = None) -> Dict:
        """
        Extract structured data.

        Args:
            parsed_data: Parsed data dictionary
            response_headers: Optional HTTP response headers for change detection

        Returns:
            Structured data dictionary
        """
        entity_data = self.extractor.extract_entity_data(parsed_data, response_headers)
        entity_data["relationships"] = self.extractor.extract_relationships(parsed_data, entity_data["uid"])
        return entity_data

    def store(self, data: Dict) -> None:
        """
        Store data in database.

        Args:
            data: Structured data dictionary
        """
        if not self.repository:
            raise RuntimeError("Repository not initialized")

        # Save entity
        entity = self.repository.save_entity(data)

        # Save relationships
        relationships = data.get("relationships", [])
        for rel in relationships:
            try:
                result = self.repository.create_relationship(
                    source_uid=rel["source_uid"],
                    target_uid=rel["target_uid"],
                    relationship_type=rel["relationship_type"],
                    metadata=rel.get("metadata"),
                )
                if result is None:
                    # Relationship creation deferred (entity doesn't exist yet)
                    logger.debug(f"Deferred relationship: {rel['source_uid']} -> {rel['target_uid']}")
            except Exception as e:
                logger.warning(f"Error creating relationship: {e}")
                import traceback
                logger.debug(traceback.format_exc())

        logger.debug(f"Stored entity: {entity.uid}")
