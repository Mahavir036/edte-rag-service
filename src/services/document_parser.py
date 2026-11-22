from pathlib import Path

from pypdf import PdfReader


def parse_markdown(file_path: Path) -> str:
    """Extract text from a Markdown file."""
    text = file_path.read_text(encoding="utf-8")
    return text


def parse_pdf(file_path: Path) -> str:
    """Extract text from a PDF file."""
    reader = PdfReader(file_path)
    pages = []

    for page in reader.pages:
        text = page.extract_text() or ""
        pages.append(text)

    return "\n".join(pages)


def parse_document(file_path: Path) -> str:
    """Extract text from a supported document."""

    suffix = file_path.suffix.lower()

    if suffix == ".md":
        return parse_markdown(file_path)

    elif suffix == ".pdf":
        return parse_pdf(file_path)

    else:
        raise ValueError(f"Unsupported file type: {suffix}")
