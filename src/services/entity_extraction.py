import re


def extract_entities(text: str) -> dict[str, list[str]]:
    """Extract system , resource and role URNs from text."""

    patterns = {
        "systems": r"urn:system:[a-zA-Z0-9_-]+",
        "resources": r"urn:resource:[a-zA-Z0-9_-]+:[a-zA-Z0-9_-]+:[a-zA-Z0-9_-]+",
        "roles": r"urn:role:[a-zA-Z0-9_-]+",
    }

    entities = {}

    for entity_type, pattern in patterns.items():
        matches = re.findall(pattern, text)
        entities[entity_type] = sorted(set(matches))

       
    return entities
