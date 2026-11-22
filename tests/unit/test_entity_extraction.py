from src.services.entity_extraction import extract_entities


def test_extract_all_entities() -> None:
    text = """
    urn:system:erp
    urn:resource:erp:table:invoices
    urn:role:intern
    """

    result = extract_entities(text)

    assert result["systems"] == ["urn:system:erp"]
    assert result["resources"] == [
        "urn:resource:erp:table:invoices"
    ]
    assert result["roles"] == ["urn:role:intern"]


def test_remove_duplicate_entities() -> None:
    text = """
     urn:system:erp
    urn:system:erp
    """

    result = extract_entities(text)
    assert result["systems"] == ["urn:system:erp"]


def test_extract_entities_from_empty_text() -> None:
    result = extract_entities("")

    assert result == {
        "systems": [],
        "resources": [],
        "roles": [],
    }


def test_ignore_invalid_entities() -> None:
    text = """
    urn:system:
    urn:resource:erp:invoices
    urn:role:
    """

    result = extract_entities(text)

    assert result == {
        "systems": [],
        "resources": [],
        "roles": [],
    }
