"""AGA page parsers."""

import logging
import re
from typing import Dict, List, Optional
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


class AGAParser:
    """Parser for AGA HTML pages."""

    def __init__(self, base_url: str = "https://architecture.digital.gov.au"):
        """
        Initialize AGA parser.

        Args:
            base_url: Base URL for AGA site
        """
        self.base_url = base_url

    def parse_entity_page(self, html: str, url: str) -> Dict:
        """
        Parse an entity page (domain, capability, policy, etc.).

        Args:
            html: HTML content
            url: Page URL

        Returns:
            Parsed data dictionary
        """
        soup = BeautifulSoup(html, "lxml")
        data = {
            "url": url,
            "slug": self._extract_slug(url),
            "uid": self._extract_uid(soup, url),
            "entity_type": self._extract_entity_type(soup, url),
            "title": self._extract_title(soup),
            "metadata": self._extract_metadata(soup),
            "content": self._extract_content(soup),
            "relationships": self._extract_relationships(soup, url),
            "relationship_urls": self._extract_relationship_urls_dict(soup, url),
        }
        return data

    def parse_search_page(self, html: str) -> List[Dict[str, str]]:
        """
        Parse search results page to extract entity URLs.

        Args:
            html: HTML content

        Returns:
            List of entity URL dictionaries
        """
        soup = BeautifulSoup(html, "lxml")
        entities = []

        # Find all result links
        # Search results typically have links in article or list items
        result_links = soup.select("article a[href], .search-result a[href], h3 a[href]")

        for link in result_links:
            href = link.get("href", "")
            if not href:
                continue

            # Make absolute URL
            full_url = urljoin(self.base_url, href)

            # Extract title
            title = link.get_text(strip=True)

            # Skip non-entity pages (contact, privacy, etc.)
            if self._is_entity_url(full_url):
                entities.append({"url": full_url, "title": title})

        return entities

    def parse_homepage(self, html: str) -> Dict[str, List[Dict[str, str]]]:
        """
        Parse homepage to extract entity URLs by type.

        Args:
            html: HTML content

        Returns:
            Dictionary mapping entity types to lists of entity URLs
        """
        soup = BeautifulSoup(html, "lxml")
        entities_by_type = {
            "domain": [],
            "capability": [],
            "policy": [],
            "standard": [],
            "design": [],
            "strategy": [],
        }

        # Find all entity links
        all_links = soup.find_all("a", href=True)

        for link in all_links:
            href = link.get("href", "")
            if not href:
                continue

            # Make absolute URL
            full_url = urljoin(self.base_url, href)

            # Extract title
            title = link.get_text(strip=True).strip()
            if not title:
                continue

            # Categorize by URL pattern - check full_url first, then href
            # Some links might be relative, so check both
            url_to_check = full_url.lower()
            href_lower = href.lower()
            
            if "/domain/" in url_to_check:
                entities_by_type["domain"].append({"url": full_url, "title": title})
            elif "/capability/" in url_to_check:
                entities_by_type["capability"].append({"url": full_url, "title": title})
            elif "/policy/" in url_to_check or ("policy" in url_to_check and "/policy/" in url_to_check):
                entities_by_type["policy"].append({"url": full_url, "title": title})
            elif "/standard/" in url_to_check:
                entities_by_type["standard"].append({"url": full_url, "title": title})
            elif "/design/" in url_to_check:
                entities_by_type["design"].append({"url": full_url, "title": title})
            elif "/strategy/" in url_to_check:
                entities_by_type["strategy"].append({"url": full_url, "title": title})

        # Deduplicate by URL
        for entity_type in entities_by_type:
            seen = set()
            unique = []
            for entity in entities_by_type[entity_type]:
                if entity["url"] not in seen:
                    seen.add(entity["url"])
                    unique.append(entity)
            entities_by_type[entity_type] = unique

        return entities_by_type

    def _extract_slug(self, url: str) -> Optional[str]:
        """Extract slug from URL."""
        parsed = urlparse(url)
        path = parsed.path.strip("/")
        if path:
            return path.split("/")[-1]
        return None

    def _extract_uid(self, soup: BeautifulSoup, url: str = "") -> Optional[str]:
        """
        Extract UID from page (e.g., CAP3, DOM2, POL10).

        Looks for patterns like "CAP3", "DOM2", "POL10", "STR4" in the page.
        Prioritizes UIDs that match the page type (e.g., CAP for capability pages).
        """
        # Determine expected type from URL
        expected_prefix = None
        if "/capability/" in url:
            expected_prefix = "CAP"
        elif "/domain/" in url:
            expected_prefix = "DOM"
        elif "/policy/" in url:
            expected_prefix = "POL"
        elif "/standard/" in url:
            expected_prefix = "STD"
        elif "/design/" in url:
            expected_prefix = "DES"
        elif "/strategy/" in url:
            expected_prefix = "STR"

        uid_pattern = re.compile(r"\b(CAP|DOM|POL|STR|STD|DES)\d+\b")
        all_uids = []

        # First, look in reference/metadata sections (most reliable location)
        metadata_sections = soup.find_all(["div", "section", "article"], class_=re.compile(r"metadata|reference|info|type", re.I))
        for section in metadata_sections:
            text = section.get_text()
            matches = list(uid_pattern.finditer(text))
            for match in matches:
                uid = match.group(0)
                all_uids.append((uid, "metadata"))
                # If this matches expected type, return immediately
                if expected_prefix and uid.startswith(expected_prefix):
                    return uid

        # If we found UIDs in metadata but none matched, check all found UIDs
        if all_uids and expected_prefix:
            for uid, _ in all_uids:
                if uid.startswith(expected_prefix):
                    return uid

        # Search all text elements for UIDs
        for element in soup.find_all(["a", "span", "div", "p", "strong", "article"]):
            text = element.get_text()
            matches = list(uid_pattern.finditer(text))
            for match in matches:
                uid = match.group(0)
                if uid not in [u[0] for u in all_uids]:
                    all_uids.append((uid, "text"))
                # If this matches expected type, return immediately
                if expected_prefix and uid.startswith(expected_prefix):
                    return uid

        # If we have UIDs but none matched expected type, return first one
        if all_uids:
            return all_uids[0][0]

        return None

    def _extract_entity_type(self, soup: BeautifulSoup, url: str) -> Optional[str]:
        """
        Extract entity type from page.

        Args:
            soup: BeautifulSoup object
            url: Page URL

        Returns:
            Entity type string
        """
        # Check URL path
        if "/domain/" in url:
            return "domain"
        elif "/capability/" in url:
            return "capability"
        elif "/policy/" in url or "policy" in url.lower():
            return "policy"
        elif "/standard/" in url:
            return "standard"
        elif "/design/" in url:
            return "design"
        elif "/strategy/" in url:
            return "strategy"

        # Check page content for type indicator
        type_indicators = soup.find_all(string=re.compile(r"Type:\s*(Domain|Capability|Policy|Standard|Design|Strategy)", re.I))
        if type_indicators:
            text = type_indicators[0].strip()
            match = re.search(r"Type:\s*(\w+)", text, re.I)
            if match:
                return match.group(1).lower()

        return None

    def _extract_title(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract title from page."""
        # Try h1 first (most reliable)
        h1 = soup.find("h1")
        if h1:
            title = h1.get_text(strip=True)
            if title:
                return title

        # Try main heading in article
        article = soup.find("article")
        if article:
            heading = article.find(["h1", "h2", "h3"])
            if heading:
                title = heading.get_text(strip=True)
                if title:
                    return title

        # Try title tag
        title_tag = soup.find("title")
        if title_tag:
            title = title_tag.get_text(strip=True)
            # Remove " | AGA" suffix if present
            title = title.replace(" | AGA", "").replace(" | Homepage | AGA", "").strip()
            if title:
                return title

        # Try meta title
        meta_title = soup.find("meta", property="og:title")
        if meta_title:
            title = meta_title.get("content", "").strip()
            if title:
                return title

        return None

    def _extract_metadata(self, soup: BeautifulSoup) -> Dict:
        """
        Extract metadata from page (mandate, status, lead agency, maturity, etc.).

        Returns:
            Metadata dictionary
        """
        metadata = {}

        # Look for structured metadata sections
        # Pattern: Paragraph with label, followed by paragraph or generic with value
        
        # Find mandate - look for paragraph with "Mandate" text
        mandate_p = soup.find("p", string=re.compile(r"^Mandate$", re.I))
        if mandate_p:
            # Get next sibling element
            next_elem = mandate_p.find_next_sibling()
            if next_elem:
                mandate_value = next_elem.get_text(strip=True)
                if mandate_value:
                    if "endorsed" in mandate_value.lower():
                        metadata["mandate"] = "endorsed"
                    elif "unendorsed" in mandate_value.lower():
                        metadata["mandate"] = "unendorsed"

        # Find status - can be in main metadata or in Policy Elements section
        # Look for paragraph with "Status" text
        status_p = soup.find("p", string=re.compile(r"^Status$", re.I))
        if status_p:
            # Get next sibling element
            next_elem = status_p.find_next_sibling()
            if next_elem:
                status_value = next_elem.get_text(strip=True)
                if status_value:
                    for status in ["drafting", "consulting", "emerging", "core", "contain", "retire"]:
                        if status in status_value.lower():
                            metadata["status"] = status
                            break
        # Also check in Policy Elements section (Status appears there for capabilities)
        policy_elements = soup.find(["h2", "h3"], string=re.compile(r"Policy Elements", re.I))
        if policy_elements and "status" not in metadata:
            # Look for article or div containing the policy metadata
            article = policy_elements.find_next("article")
            if not article:
                # Try getting all following siblings
                current = policy_elements.find_next_sibling()
                section_text = ""
                for _ in range(15):
                    if current and current.name not in ["h1", "h2", "h3"]:
                        section_text += current.get_text() + " "
                        current = current.find_next_sibling()
                    else:
                        break
            else:
                section_text = article.get_text()
            
            # Look for Status pattern: "Status:" followed by value
            status_match = re.search(r"Status[:\s]+(\w+)", section_text, re.I)
            if status_match:
                status_val = status_match.group(1).lower()
                if status_val in ["drafting", "consulting", "emerging", "core", "contain", "retire"]:
                    metadata["status"] = status_val

        # Find lead agency - look for "Lead Agency:" pattern
        agency_patterns = [
            soup.find("p", string=re.compile(r"Lead Agency", re.I)),
            soup.find(string=re.compile(r"Lead Agency", re.I)),
        ]
        for agency_elem in agency_patterns:
            if agency_elem:
                parent = agency_elem.find_parent() if hasattr(agency_elem, "find_parent") else agency_elem
                if parent:
                    text = parent.get_text()
                    # Look for common agency patterns
                    agencies = [
                        "Digital Transformation Agency",
                        "Australian Signals Directorate",
                        "Department of Finance",
                        "Attorney-General's Department",
                        "Department of Home Affairs",
                        "Services Australia",
                    ]
                    for agency in agencies:
                        if agency.lower() in text.lower():
                            metadata["lead_agency"] = agency
                            break
                if "lead_agency" in metadata:
                    break

        # Look for maturity information (if it exists on the page)
        maturity_patterns = [
            soup.find(string=re.compile(r"Maturity", re.I)),
            soup.find(string=re.compile(r"Lifecycle", re.I)),
            soup.find(string=re.compile(r"State", re.I)),
        ]
        for maturity_elem in maturity_patterns:
            if maturity_elem:
                parent = maturity_elem.find_parent() if hasattr(maturity_elem, "find_parent") else maturity_elem
                if parent:
                    text = parent.get_text()
                    # Extract maturity/state value
                    # Common values: "Mature", "Emerging", "Deprecated", etc.
                    maturity_match = re.search(r"(Mature|Emerging|Deprecated|Retired|Active|Inactive)", text, re.I)
                    if maturity_match:
                        metadata["maturity"] = maturity_match.group(1).lower()
                    break

        return metadata

    def _extract_content(self, soup: BeautifulSoup) -> Dict:
        """
        Extract content sections (definition, purpose, objectives, etc.).

        Returns:
            Content dictionary
        """
        content = {}

        # Extract definition
        def_heading = soup.find(["h2", "h3"], string=re.compile(r"Definition", re.I))
        if def_heading:
            def_section = self._extract_section_text(def_heading)
            if def_section:
                content["definition"] = def_section

        # Extract purpose
        purpose_heading = soup.find(["h2", "h3"], string=re.compile(r"Purpose", re.I))
        if purpose_heading:
            purpose_section = self._extract_section_text(purpose_heading)
            if purpose_section:
                content["purpose"] = purpose_section

        # Extract objectives
        objectives_heading = soup.find(["h2", "h3"], string=re.compile(r"Objectives", re.I))
        if objectives_heading:
            objectives_list = self._extract_list_items(objectives_heading)
            if objectives_list:
                content["objectives"] = objectives_list

        # Extract policy elements (for policies)
        policy_elements_heading = soup.find(["h2", "h3"], string=re.compile(r"Policy Elements", re.I))
        if policy_elements_heading:
            policy_elements = self._extract_policy_elements(policy_elements_heading)
            if policy_elements:
                content["policy_elements"] = policy_elements

        return content

    def _extract_section_text(self, heading) -> Optional[str]:
        """Extract text from a section following a heading."""
        section_text = []
        current = heading.find_next_sibling()

        while current and current.name not in ["h1", "h2", "h3"]:
            if current.name == "p":
                text = current.get_text(strip=True)
                if text:
                    section_text.append(text)
            elif current.name in ["ul", "ol"]:
                # Include list text
                text = current.get_text(strip=True)
                if text:
                    section_text.append(text)
            current = current.find_next_sibling()

        return "\n\n".join(section_text) if section_text else None

    def _extract_list_items(self, heading) -> Optional[List[str]]:
        """Extract list items from a section following a heading."""
        items = []
        current = heading.find_next_sibling()

        while current and current.name not in ["h1", "h2", "h3"]:
            if current.name in ["ul", "ol"]:
                for li in current.find_all("li"):
                    text = li.get_text(strip=True)
                    if text:
                        items.append(text)
            current = current.find_next_sibling()

        return items if items else None

    def _extract_policy_elements(self, heading) -> Optional[List[Dict]]:
        """Extract policy elements from a section."""
        elements = []
        current = heading.find_next_sibling()

        while current and current.name not in ["h1", "h2", "h3"]:
            if current.name == "article":
                # Extract policy element
                strong = current.find("strong")
                if strong:
                    element_name = strong.get_text(strip=True)
                    element_text = current.get_text(strip=True).replace(element_name, "").strip()
                    elements.append({"name": element_name, "text": element_text})
            current = current.find_next_sibling()

        return elements if elements else None

    def _extract_relationships(self, soup: BeautifulSoup, base_url: str = "") -> Dict[str, List[str]]:
        """
        Extract relationships (domains, capabilities, policies, standards, designs, strategies).

        Args:
            soup: BeautifulSoup object
            base_url: Base URL for making absolute URLs

        Returns:
            Dictionary mapping relationship types to lists of UIDs
        """
        relationships = {
            "domains": [],
            "capabilities": [],
            "policies": [],
            "standards": [],
            "designs": [],
            "strategies": [],
        }

        # Look for relationship sections
        # Common headings: "Domains", "Policies", "Standards", "Designs", "Strategic Alignment"

        # Find domains
        domains_heading = soup.find(["h2", "h3"], string=re.compile(r"Domains?", re.I))
        if domains_heading:
            relationships["domains"] = self._extract_relationship_uids(domains_heading)

        # Find policies
        policies_heading = soup.find(["h2", "h3"], string=re.compile(r"Polic", re.I))
        if policies_heading:
            relationships["policies"] = self._extract_relationship_uids(policies_heading)

        # Find standards
        standards_heading = soup.find(["h2", "h3"], string=re.compile(r"Standards?", re.I))
        if standards_heading:
            relationships["standards"] = self._extract_relationship_uids(standards_heading)

        # Find designs
        designs_heading = soup.find(["h2", "h3"], string=re.compile(r"Designs?", re.I))
        if designs_heading:
            relationships["designs"] = self._extract_relationship_uids(designs_heading)

        # Find strategies
        strategies_heading = soup.find(["h2", "h3"], string=re.compile(r"Strategic Alignment|Strateg", re.I))
        if strategies_heading:
            relationships["strategies"] = self._extract_relationship_uids(strategies_heading)

        # Find capabilities (usually in domain pages)
        capabilities_heading = soup.find(["h2", "h3"], string=re.compile(r"Capabilities?", re.I))
        if capabilities_heading:
            relationships["capabilities"] = self._extract_relationship_uids(capabilities_heading)

        return relationships

    def _extract_relationship_urls_dict(self, soup: BeautifulSoup, base_url: str) -> Dict[str, List[Dict[str, str]]]:
        """
        Extract relationship URLs and UIDs for all relationship types.

        Args:
            soup: BeautifulSoup object
            base_url: Base URL for making absolute URLs

        Returns:
            Dictionary mapping relationship types to lists of dicts with 'uid' and 'url'
        """
        relationship_urls = {
            "domains": [],
            "capabilities": [],
            "policies": [],
            "standards": [],
            "designs": [],
            "strategies": [],
        }

        # Find domains
        domains_heading = soup.find(["h2", "h3"], string=re.compile(r"Domains?", re.I))
        if domains_heading:
            relationship_urls["domains"] = self._extract_relationship_urls(domains_heading, base_url)

        # Find policies
        policies_heading = soup.find(["h2", "h3"], string=re.compile(r"Polic", re.I))
        if policies_heading:
            relationship_urls["policies"] = self._extract_relationship_urls(policies_heading, base_url)

        # Find standards
        standards_heading = soup.find(["h2", "h3"], string=re.compile(r"Standards?", re.I))
        if standards_heading:
            relationship_urls["standards"] = self._extract_relationship_urls(standards_heading, base_url)

        # Find designs
        designs_heading = soup.find(["h2", "h3"], string=re.compile(r"Designs?", re.I))
        if designs_heading:
            relationship_urls["designs"] = self._extract_relationship_urls(designs_heading, base_url)

        # Find strategies
        strategies_heading = soup.find(["h2", "h3"], string=re.compile(r"Strategic Alignment|Strateg", re.I))
        if strategies_heading:
            relationship_urls["strategies"] = self._extract_relationship_urls(strategies_heading, base_url)

        # Find capabilities
        capabilities_heading = soup.find(["h2", "h3"], string=re.compile(r"Capabilities?", re.I))
        if capabilities_heading:
            relationship_urls["capabilities"] = self._extract_relationship_urls(capabilities_heading, base_url)

        return relationship_urls

    def _extract_relationship_uids(self, heading) -> List[str]:
        """Extract UIDs from relationship section."""
        uids = []
        current = heading.find_next_sibling()

        # Look for UIDs in links and text
        uid_pattern = re.compile(r"\b(CAP|DOM|POL|STR|STD|DES)\d+\b")

        while current and current.name not in ["h1", "h2", "h3"]:
            text = current.get_text()
            matches = uid_pattern.findall(text)
            for match in matches:
                # Reconstruct full UID
                full_match = uid_pattern.search(text)
                if full_match:
                    uid = full_match.group(0)
                    if uid not in uids:
                        uids.append(uid)

            # Also check links
            for link in current.find_all("a"):
                href = link.get("href", "")
                text = link.get_text()
                match = uid_pattern.search(text)
                if match:
                    uid = match.group(0)
                    if uid not in uids:
                        uids.append(uid)

            current = current.find_next_sibling()

        return uids

    def _extract_relationship_urls(self, heading, base_url: str) -> List[Dict[str, str]]:
        """
        Extract relationship URLs and UIDs from a relationship section.

        Args:
            heading: Heading element for the relationship section
            base_url: Base URL for making absolute URLs

        Returns:
            List of dicts with 'uid' and 'url' keys
        """
        relationships = []
        current = heading.find_next_sibling()
        uid_pattern = re.compile(r"\b(CAP|DOM|POL|STR|STD|DES)\d+\b")

        # Look for links in the section
        count = 0
        while current and current.name not in ["h1", "h2", "h3"] and count < 30:
            # Find all links in this element and its children
            links = current.find_all("a", href=True)
            for link in links:
                href = link.get("href", "")
                if not href:
                    continue
                
                # Make absolute URL
                from urllib.parse import urljoin
                full_url = urljoin(base_url, href)
                
                # Skip if not an entity URL
                if not self._is_entity_url(full_url):
                    continue
                
                # Extract UID from link text or nearby text
                link_text = link.get_text(strip=True)
                uid_match = uid_pattern.search(link_text)
                
                if uid_match:
                    uid = uid_match.group(0)
                    # Check if we already have this UID
                    if not any(r.get("uid") == uid for r in relationships):
                        relationships.append({"uid": uid, "url": full_url})
                else:
                    # Try to find UID in parent element or nearby text
                    parent = link.find_parent()
                    if parent:
                        parent_text = parent.get_text()
                        uid_match = uid_pattern.search(parent_text)
                        if uid_match:
                            uid = uid_match.group(0)
                            if not any(r.get("uid") == uid for r in relationships):
                                relationships.append({"uid": uid, "url": full_url})
            
            current = current.find_next_sibling()
            count += 1

        return relationships

    def _is_entity_url(self, url: str) -> bool:
        """Check if URL is an entity page."""
        entity_paths = ["/domain/", "/capability/", "/policy/", "/standard/", "/design/", "/strategy/"]
        return any(path in url for path in entity_paths)
