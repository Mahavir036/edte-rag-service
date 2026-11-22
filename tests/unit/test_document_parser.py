from pathlib import Path
from unittest.mock import MagicMock

import pytest

from src.services.document_parser import (
    parse_document,
    parse_markdown,
    parse_pdf,
)


def test_parse_markdown(tmp_path: Path) -> None:
    file_path = tmp_path / "sample.md"
    file_path.write_text("# company policy\nInterns cannot modify invoices.")

    Content = parse_markdown(file_path)

    assert "# company policy" in Content
    assert "Interns cannot modify invoices." in Content


def test_parse_pdf(monkeypatch: pytest.MonkeyPatch) -> None:
    mock_reader = MagicMock()
    mock_reader.pages = [
        MagicMock(),
        MagicMock(),
    ]
    mock_reader.pages[0].extract_text.return_value = "First page"
    mock_reader.pages[1].extract_text.return_value = "Second page"

    monkeypatch.setattr(
        "src.services.document_parser.PdfReader",
        lambda file_path: mock_reader, )

    Content = parse_pdf(Path("sample.pdf"))

    assert Content == "First page\nSecond page"


def test_parse_document_markdown(tmp_path: Path) -> None:
    file_path = tmp_path / "sample.md"
    file_path.write_text("Hello from Markdown.")

    content = parse_document(file_path)

    assert content == "Hello from Markdown."


def test_parse_document_unsupported_file() -> None:
    with pytest.raises(ValueError):

        parse_document(Path("sample.docx"))
