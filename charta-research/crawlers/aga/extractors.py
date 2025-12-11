"""AGA data extractors."""

import logging
import re
from typing import Dict, List, Optional

from database.models import EntityType, MandateType, StatusType

logger = logging.getLogger(__name__)


class AGAExtractor:
    """Extractor for structured data from parsed AGA pages."""

    @staticmethod
    def extract_entity_data(parsed_data: Dict, response_headers: Optional[Dict] = None) -> Dict:
        """
        Extract structured entity data from parsed page.

        Args:
            parsed_data: Parsed data dictionary from parser
            response_headers: Optional HTTP response headers for change detection

        Returns:
            Structured entity data dictionary
        """
        entity_type_str = parsed_data.get("entity_type", "").lower()
        entity_type = AGAExtractor._map_entity_type(entity_type_str)

        # Extract UID and number
        uid = parsed_data.get("uid")
        # If no UID found, generate one from slug/URL
        if not uid or uid == "":
            slug = parsed_data.get("slug", "")
            if slug:
                # Generate UID from entity type and slug
                prefix = entity_type.value[:3].upper()
                # Try to extract number from slug or use hash
                import hashlib
                slug_hash = hashlib.md5(slug.encode()).hexdigest()[:4]
                uid = f"{prefix}{slug_hash}"
            else:
                # Last resort: use URL hash
                url = parsed_data.get("url", "")
                import hashlib
                url_hash = hashlib.md5(url.encode()).hexdigest()[:6]
                prefix = entity_type.value[:3].upper()
                uid = f"{prefix}{url_hash}"
        number = AGAExtractor._extract_number_from_uid(uid)

        # Extract change detection metadata from response headers
        etag = None
        last_modified = None
        if response_headers:
            etag = response_headers.get("ETag")
            last_modified = response_headers.get("Last-Modified")
        
        data = {
            "uid": uid,
            "entity_type": entity_type,
            "title": parsed_data.get("title", ""),
            "slug": parsed_data.get("slug"),
            "url": parsed_data.get("url", ""),
            "description": None,
            "definition": parsed_data.get("content", {}).get("definition"),
            "purpose": parsed_data.get("content", {}).get("purpose"),
            "objectives": parsed_data.get("content", {}).get("objectives"),
            "content": parsed_data.get("content", {}),
            # Change detection metadata
            "etag": etag,
            "last_modified_header": last_modified,
        }

        # Add metadata
        metadata = parsed_data.get("metadata", {})
        if "mandate" in metadata:
            try:
                data["mandate"] = MandateType(metadata["mandate"].lower())
            except ValueError:
                data["mandate"] = None

        if "status" in metadata:
            try:
                data["status"] = StatusType(metadata["status"].lower())
            except ValueError:
                data["status"] = None

        if "lead_agency" in metadata:
            data["lead_agency"] = metadata["lead_agency"]

        if "maturity" in metadata:
            data["maturity"] = metadata["maturity"]

        # Add type-specific metadata
        if entity_type == EntityType.DOMAIN:
            data["domain_number"] = number
        elif entity_type == EntityType.CAPABILITY:
            data["capability_number"] = number
            # Extract domain from relationships
            relationships = parsed_data.get("relationships", {})
            domains = relationships.get("domains", [])
            if domains:
                data["domain_uid"] = domains[0]  # Usually one domain per capability
        elif entity_type == EntityType.POLICY:
            data["policy_number"] = uid if uid.startswith("POL") else None
            data["policy_elements"] = parsed_data.get("content", {}).get("policy_elements")
        elif entity_type == EntityType.STANDARD:
            data["standard_number"] = uid if uid.startswith("STD") else None
        elif entity_type == EntityType.DESIGN:
            data["design_number"] = uid if uid.startswith("DES") else None
        elif entity_type == EntityType.STRATEGY:
            data["strategy_number"] = uid if uid.startswith("STR") else None

        return data

    @staticmethod
    def extract_relationships(parsed_data: Dict, source_uid: str) -> List[Dict]:
        """
        Extract relationship data from parsed page.

        Args:
            parsed_data: Parsed data dictionary
            source_uid: Source entity UID

        Returns:
            List of relationship dictionaries
        """
        relationships = []
        rel_data = parsed_data.get("relationships", {})

        # Map relationship types
        rel_mapping = {
            "domains": "belongs_to",
            "capabilities": "related_to",
            "policies": "references",
            "standards": "references",
            "designs": "references",
            "strategies": "references",
        }

        for rel_type, uids in rel_data.items():
            if uids and rel_type in rel_mapping:
                relationship_type = rel_mapping[rel_type]
                for target_uid in uids:
                    relationships.append(
                        {
                            "source_uid": source_uid,
                            "target_uid": target_uid,
                            "relationship_type": relationship_type,
                            "metadata": {"source": "aga", "extracted_from": parsed_data.get("url")},
                        }
                    )

        return relationships

    @staticmethod
    def _map_entity_type(entity_type_str: str) -> EntityType:
        """Map entity type string to EntityType enum."""
        mapping = {
            "domain": EntityType.DOMAIN,
            "capability": EntityType.CAPABILITY,
            "policy": EntityType.POLICY,
            "standard": EntityType.STANDARD,
            "design": EntityType.DESIGN,
            "strategy": EntityType.STRATEGY,
        }
        return mapping.get(entity_type_str.lower(), EntityType.CAPABILITY)

    @staticmethod
    def _extract_number_from_uid(uid: str) -> Optional[int]:
        """Extract number from UID (e.g., "CAP3" -> 3)."""
        if not uid:
            return None
        match = re.search(r"\d+", uid)
        if match:
            return int(match.group(0))
        return None
