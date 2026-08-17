"""Shared helpers: template loading, markdown rendering, error formatting."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Optional

import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
TEMPLATE_DIR = BASE_DIR / "templates"

EXPECTED_COLUMNS = ("Test ID", "Test Case Title", "Description", "QA Status")


class TemplateNotFoundError(Exception):
    pass


class InvalidTemplateError(Exception):
    pass


def load_template() -> str:
    """Read the first .md/.txt template file in the templates folder."""
    if not TEMPLATE_DIR.exists():
        raise TemplateNotFoundError("Template folder is empty or missing — add a template file to templates/.")
    candidates = sorted(TEMPLATE_DIR.glob("*.md")) + sorted(TEMPLATE_DIR.glob("*.txt"))
    if not candidates:
        raise TemplateNotFoundError("Template folder is empty or missing — add a template file to templates/.")
    content = candidates[0].read_text(encoding="utf-8", errors="replace").strip()
    if not content:
        raise InvalidTemplateError("The template file is empty. Add content to the template in templates/.")
    return content


def render_markdown(text: str) -> None:
    """Render markdown in the UI, avoiding unsafe HTML."""
    st.markdown(text, unsafe_allow_html=False)


_PIPE_CELL = re.compile(r"(?<!\\)\|")


def _split_row(row: str) -> list[str]:
    """Split a markdown table row into cells, honoring escaped pipes.

    Keeps empty cells (e.g. the trailing empty QA Status column) and drops the
    leading/trailing empties created by the outer pipes.
    """
    cells = [c.strip() for c in _PIPE_CELL.split(row)]
    while cells and cells[0] == "":
        cells.pop(0)
    while cells and cells[-1] == "":
        cells.pop()
    return cells


def normalize_table(raw: str) -> str:
    """Rebuild the test-case table from a model response as clean markdown.

    Tolerates preamble/notes, missing separator rows, code fences, and broken
    pipes. Falls back to returning the raw text unchanged when no usable table
    is found.
    """
    raw = raw.strip()
    if not raw:
        return raw

    lines = raw.splitlines()
    header_idx: Optional[int] = None
    header_cells: list[str] = []
    for i, line in enumerate(lines):
        if "|" not in line:
            continue
        cells = _split_row(line)
        if cells and cells[0].lower().startswith("test id"):
            header_idx = i
            header_cells = cells
            break

    if header_idx is None:
        return raw

    col_pos: dict[int, int] = {}
    for out_col, name in enumerate(EXPECTED_COLUMNS):
        for in_col, cell in enumerate(header_cells):
            if cell.lower() == name.lower():
                col_pos[out_col] = in_col
                break
    if not col_pos:
        return raw

    width = len(EXPECTED_COLUMNS)
    body: list[list[str]] = []
    for line in lines[header_idx + 1 :]:
        line = line.strip()
        if not line or "|" not in line:
            continue
        if re.fullmatch(r"[\s|:\-]+", line):
            continue
        cells = _split_row(line)
        if len(cells) < 2:
            continue
        row = [""] * width
        for out_col, in_col in col_pos.items():
            if in_col < len(cells):
                row[out_col] = cells[in_col]
        if not row[0]:
            continue
        body.append(row)

    if not body:
        return raw

    out = [f"| {' | '.join(EXPECTED_COLUMNS)} |", "|---|---|---|---|"]
    for row in body:
        cells = " | ".join(c.replace("|", "\\|") for c in row)
        out.append(f"| {cells} |")
    return "\n".join(out)


def format_error(exc: Exception) -> str:
    """User-friendly error message; never leaks secrets or stack traces."""
    message = getattr(exc, "message", None) or str(exc)
    return message or exc.__class__.__name__
