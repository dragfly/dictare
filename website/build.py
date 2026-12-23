#!/usr/bin/env python3
"""Build and verify the explicit public output for dictare.io."""

import argparse
import json
import re
import shutil
from pathlib import Path

import markdown
import yaml

ROOT = Path(__file__).resolve().parent
PAGES_DIR = ROOT / "docs" / "pages"
TEMPLATE = ROOT / "docs" / "template.html"
STATIC_ROOT_FILES = (
    "index.html",
    "robots.txt",
    "favicon.ico",
    "icon.svg",
    "logo.png",
    "logo_purple.png",
)
GENERATED_ROOT_FILES = {"404.html", "version.json"}
INTERNAL_SOURCE_PATHS = {
    "NOTES.md",
    "build.py",
    "dev.sh",
    "index_stub.html",
    "requirements.txt",
    "docs/template.html",
    "docs/pages",
    ".wrangler",
}
NOT_FOUND_HTML = (
    '<!doctype html><html lang="en"><meta charset="utf-8">'
    '<meta name="robots" content="noindex"><title>Not found | Dictare</title>'
    '<h1>Page not found</h1><p><a href="/">Dictare</a> · '
    '<a href="/docs/">Documentation</a></p></html>\n'
)


def parse_page(path):
    """Parse one Markdown document with YAML frontmatter."""
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.+?)\n---\n(.+)", text, re.DOTALL)
    if not match:
        return None

    metadata = yaml.safe_load(match.group(1))
    if not isinstance(metadata, dict) or not isinstance(metadata.get("title"), str):
        raise ValueError(f"Invalid documentation metadata: {path.name}")

    stem = path.stem
    slug_match = re.match(r"\d+-(.+)", stem)
    metadata["slug"] = slug_match.group(1) if slug_match else stem
    order_match = re.match(r"(\d+)", stem)
    metadata["order"] = int(order_match.group(1)) if order_match else 99
    metadata["body"] = match.group(2)
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", metadata["slug"]):
        raise ValueError(f"Invalid documentation slug: {path.name}")
    return metadata


def load_pages():
    """Read source Markdown and return its pages in published order."""
    pages = []
    for markdown_file in sorted(PAGES_DIR.glob("*.md")):
        if markdown_file.is_symlink():
            raise ValueError(f"Documentation source must not be a symlink: {markdown_file.name}")
        page = parse_page(markdown_file)
        if page is not None:
            pages.append(page)

    pages.sort(key=lambda page: page["order"])
    slugs = [page["slug"] for page in pages]
    if not pages or len(slugs) != len(set(slugs)):
        raise ValueError("Documentation pages must have unique slugs and include at least one page")
    return pages


def build_sidebar(pages, current_slug):
    """Generate the docs sidebar using the public documentation routes."""
    lines = []
    for page in pages:
        active = ' class="active"' if page["slug"] == current_slug else ""
        lines.append(f'<a href="/docs/{page["slug"]}/" {active}>{page["title"]}</a>')
    return "\n                ".join(lines)


def build_page(page, template, pages):
    """Render one documentation page into HTML."""
    renderer = markdown.Markdown(
        extensions=["fenced_code", "tables", "toc"],
        extension_configs={
            "toc": {
                "permalink": True,
                "permalink_class": "anchor-link",
                "toc_depth": "2-3",
            },
        },
    )
    html_content = renderer.convert(page["body"])
    toc_html = getattr(renderer, "toc", "")
    html = template
    html = html.replace("{{title}}", page["title"])
    html = html.replace("{{description}}", page.get("description", ""))
    html = html.replace("{{content}}", html_content)
    html = html.replace("{{sidebar}}", build_sidebar(pages, page["slug"]))
    html = html.replace("{{toc}}", toc_html)
    return html


def build_docs_index(pages):
    """Build the /docs/ index redirect to the first published page."""
    first_page = pages[0]
    return (
        "<!DOCTYPE html><html><head>"
        f'<meta http-equiv="refresh" content="0;url=/docs/{first_page["slug"]}/">'
        f'<link rel="canonical" href="/docs/{first_page["slug"]}/">'
        "</head><body></body></html>"
    )


def resolve_output_dir(path):
    """Require an explicit output outside the private site source directory."""
    if path.is_symlink():
        raise ValueError("Public output directory must not be a symlink")
    output_dir = path.expanduser().resolve()
    try:
        output_dir.relative_to(ROOT)
    except ValueError:
        return output_dir
    else:
        raise ValueError("Public output directory must be outside the Dictare source directory")


def prepare_empty_output(output_dir):
    """Create a new output directory or accept an existing empty one."""
    if output_dir.exists():
        if not output_dir.is_dir() or any(output_dir.iterdir()):
            raise ValueError("Public output directory must be empty before building")
    else:
        output_dir.mkdir(parents=True)


def write_public_output(output_dir, pages):
    """Copy the explicit public files and render documentation to output_dir."""
    prepare_empty_output(output_dir)

    for name in STATIC_ROOT_FILES:
        source = ROOT / name
        if not source.is_file() or source.is_symlink():
            raise ValueError(f"Required public file is missing or unsafe: {name}")
        shutil.copyfile(source, output_dir / name)

    template = TEMPLATE.read_text(encoding="utf-8")
    for page in pages:
        destination = output_dir / "docs" / page["slug"] / "index.html"
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(build_page(page, template, pages), encoding="utf-8")

    docs_index = output_dir / "docs" / "index.html"
    docs_index.parent.mkdir(parents=True, exist_ok=True)
    docs_index.write_text(build_docs_index(pages), encoding="utf-8")
    (output_dir / "404.html").write_text(NOT_FOUND_HTML, encoding="utf-8")


def verify_public_output(output_dir, pages, require_version=False):
    """Assert that output contains only public assets and every docs route."""
    if not output_dir.is_dir() or output_dir.is_symlink():
        raise ValueError("Public output directory is missing or unsafe")

    output_entries = list(output_dir.rglob("*"))
    if any(entry.is_symlink() for entry in output_entries):
        raise ValueError("Public output must not contain symlinks")
    actual_files = sorted(
        entry.relative_to(output_dir).as_posix()
        for entry in output_entries
        if entry.is_file()
    )

    expected_files = set(STATIC_ROOT_FILES) | GENERATED_ROOT_FILES | {"docs/index.html"}
    expected_files.update(f'docs/{page["slug"]}/index.html' for page in pages)
    if not require_version:
        expected_files.remove("version.json")
    if set(actual_files) != expected_files:
        raise ValueError("Public output manifest does not match the approved Dictare asset set")

    if any(
        relative == private_path or relative.startswith(f"{private_path}/")
        for relative in actual_files
        for private_path in INTERNAL_SOURCE_PATHS
    ):
        raise ValueError("Private source file found in public output")
    if require_version:
        version = json.loads((output_dir / "version.json").read_text(encoding="utf-8"))
        if set(version) != {"commit", "time", "pipeline"} or not all(
            isinstance(value, str) for value in version.values()
        ):
            raise ValueError("Public version metadata has an unexpected shape")

    home_html = (output_dir / "index.html").read_text(encoding="utf-8")
    if 'href="/docs/"' not in home_html:
        raise ValueError("Public homepage is missing its documentation link")

    docs_index_html = (output_dir / "docs" / "index.html").read_text(encoding="utf-8")
    first_slug = pages[0]["slug"]
    if f"url=/docs/{first_slug}/" not in docs_index_html:
        raise ValueError("Public documentation index is missing its overview redirect")

    for page in pages:
        page_path = output_dir / "docs" / page["slug"] / "index.html"
        page_html = page_path.read_text(encoding="utf-8")
        for linked_page in pages:
            route = f'href="/docs/{linked_page["slug"]}/"'
            if route not in page_html:
                raise ValueError(f"Documentation navigation is missing {route}")

    return actual_files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        required=True,
        help="new, empty public output directory outside the site source tree",
    )
    parser.add_argument(
        "--verify-only",
        action="store_true",
        help="validate an already-built public output directory, including version.json",
    )
    args = parser.parse_args()
    output_dir = resolve_output_dir(args.output_dir)
    pages = load_pages()

    if not args.verify_only:
        write_public_output(output_dir, pages)
    manifest = verify_public_output(output_dir, pages, require_version=args.verify_only)
    print(json.dumps({"status": "pass", "public_files": manifest}, indent=2))


if __name__ == "__main__":
    main()
