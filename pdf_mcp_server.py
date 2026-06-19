"""MCP server exposing PDF tools for the research assistant."""

from __future__ import annotations

import os
import re
from pathlib import Path

import pdfplumber
from mcp.server.fastmcp import FastMCP

PDF_DIR = Path(os.getenv("PDF_DIRECTORY", "./pdfs")).resolve()

mcp = FastMCP("pdf-tools")


def _resolve_pdf(filename: str) -> Path:
    path = (PDF_DIR / filename).resolve()
    if not str(path).startswith(str(PDF_DIR)):
        raise ValueError("Invalid path: access outside PDF directory is not allowed.")
    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {filename}")
    if path.suffix.lower() != ".pdf":
        raise ValueError(f"Not a PDF file: {filename}")
    return path


@mcp.tool()
def list_pdfs() -> str:
    """List all PDF files in the documents directory with file sizes."""
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    pdfs = sorted(PDF_DIR.glob("*.pdf"))
    if not pdfs:
        return f"No PDF files found in {PDF_DIR}. Place .pdf files there and try again."

    lines = [f"PDF directory: {PDF_DIR}", f"Found {len(pdfs)} file(s):", ""]
    for p in pdfs:
        size_kb = p.stat().st_size / 1024
        lines.append(f"- {p.name} ({size_kb:.1f} KB)")
    return "\n".join(lines)


@mcp.tool()
def extract_pdf_text(filename: str, start_page: int = 1, end_page: int | None = None) -> str:
    """Extract text from specific page range of a PDF file."""
    path = _resolve_pdf(filename)
    end = end_page if end_page is not None else start_page

    with pdfplumber.open(path) as pdf:
        total = len(pdf.pages)
        if start_page > total:
            return f"Error: start_page {start_page} exceeds total pages ({total}) in {filename}."
        end = min(end, total)

        chunks: list[str] = []
        for page_num in range(start_page, end + 1):
            text = pdf.pages[page_num - 1].extract_text() or ""
            text = text.strip()
            chunks.append(f"--- [{filename}, page {page_num}/{total}] ---\n{text or '(empty page)'}")

    header = f"Extracted pages {start_page}-{end} from {filename} ({total} pages total)\n\n"
    return header + "\n\n".join(chunks)


@mcp.tool()
def search_in_pdfs(
    query: str, filename: str | None = None, max_results: int = 5
) -> str:
    """Search for a keyword or phrase across PDF files; returns matching snippets with page numbers."""
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    pattern = re.compile(re.escape(query), re.IGNORECASE)

    if filename:
        targets = [_resolve_pdf(filename)]
    else:
        targets = sorted(PDF_DIR.glob("*.pdf"))
        if not targets:
            return f"No PDF files found in {PDF_DIR}."

    matches: list[str] = []
    for path in targets:
        with pdfplumber.open(path) as pdf:
            for i, page in enumerate(pdf.pages, start=1):
                text = page.extract_text() or ""
                if not pattern.search(text):
                    continue

                for line in text.splitlines():
                    if pattern.search(line):
                        snippet = line.strip()[:300]
                        matches.append(f"[{path.name}, p.{i}] {snippet}")
                        if len(matches) >= max_results:
                            break
                if len(matches) >= max_results:
                    break
        if len(matches) >= max_results:
            break

    if not matches:
        scope = filename or "any PDF"
        return f'No matches for "{query}" in {scope}.'

    header = f'Found {len(matches)} match(es) for "{query}":\n\n'
    return header + "\n".join(matches)


@mcp.tool()
def get_pdf_metadata(filename: str) -> str:
    """Get metadata for a PDF: page count, file size, and document info fields."""
    path = _resolve_pdf(filename)
    size_kb = path.stat().st_size / 1024

    with pdfplumber.open(path) as pdf:
        meta = pdf.metadata or {}
        lines = [
            f"File: {filename}",
            f"Pages: {len(pdf.pages)}",
            f"Size: {size_kb:.1f} KB",
            "",
            "Document metadata:",
        ]
        if meta:
            for key, value in meta.items():
                if value:
                    lines.append(f"  {key}: {value}")
        else:
            lines.append("  (none)")
    return "\n".join(lines)


if __name__ == "__main__":
    mcp.run()
