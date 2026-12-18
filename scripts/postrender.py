"""Quarto post-render step: on the web, an acronym links to its entry on the Acronyms page (the extension only links within a page)."""
import os
import re
from pathlib import Path

if os.environ.get("QUARTO_PROJECT_OUTPUT_DIR"):
    root = Path(os.environ["QUARTO_PROJECT_OUTPUT_DIR"])
    target = root / "acronyms.html"
    for page in root.rglob("*.html"):
        if "site_libs" in page.parts or page == target:
            continue
        depth = len(page.relative_to(root).parts) - 1
        prefix = "../" * depth + "acronyms.html"
        text = page.read_text()
        new = re.sub(r'href="#(acronyms_[A-Za-z0-9_]+)"', lambda m: f'href="{prefix}#{m.group(1)}"', text)
        if new != text:
            page.write_text(new)
