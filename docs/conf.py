"""Sphinx configuration for the Mars Rover Kata."""

import re
from pathlib import Path
from posixpath import relpath

project = "Mars Rover Kata"
copyright = "2026, Milica Radivojevic"
author = "Milica Radivojevic"
repository_url = "https://github.com/milicarad03/agentic-sdlc-milica-radivojevic"

extensions = [
    "sphinx_wagtail_theme",
    "myst_parser",
    "sphinx_new_tab_link",
]

new_tab_link_show_external_link_icon = True
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

html_theme = "sphinx_wagtail_theme"
html_theme_options = {
    "project_name": project,
    "github_url": repository_url,
    "footer_links": "",
}
html_show_copyright = True
html_last_updated_fmt = "%b %d, %Y"
html_show_sphinx = False

myst_enable_extensions = ["colon_fence", "deflist", "tasklist"]
myst_heading_anchors = 6


def link_to_overview(app, docname, source):
    """Send links to the root README to its rendered page, retaining anchors."""
    docs = Path(app.srcdir)
    markdown = docs / f"{docname}.md"
    if not markdown.is_file():
        return
    root_readme = docs.parent / "README.md"
    original = relpath(root_readme, markdown.parent)
    rendered = relpath(docs / "project-overview.md", markdown.parent)
    pattern = rf"(?<=\]\(){re.escape(original)}(?=[#)])"
    source[0] = re.sub(pattern, rendered, source[0])


def resolve_readme_downloads(app, relative_path, parent_docname, content):
    """Resolve the included README's repository-root file links for MyST."""
    if relative_path != Path("../README.md") or parent_docname != "project-overview":
        return
    repo = Path(app.srcdir).parent

    def rebase(match):
        target = match[0]
        return f"../{target}" if (repo / target).is_file() else target

    # Links to docs/ are rebased by the include directive's relative-docs option.
    content[0] = re.sub(r"(?<=\]\()[\w.-]+(?=\))", rebase, content[0])


def setup(app):
    app.connect("source-read", link_to_overview)
    app.connect("include-read", resolve_readme_downloads)
