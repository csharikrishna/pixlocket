"""Command-line tools for PixLocket."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from src.codebase_bundler import BundlerError, bundle_codebase, read_zip_to_files
from src.png_bundle import (
    PNGError,
    embed_html_source,
    extract_html_source,
    inspect_png,
    validate_png,
)
from src.templates import list_templates, render_template


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pixlocket",
        description="Validate/inspect PNGs and embed/extract dual-nature HTML or web codebases.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    validate = sub.add_parser("validate", help="Validate PNG chunk structure and CRCs.")
    validate.add_argument("image", type=Path)

    inspect_cmd = sub.add_parser("inspect", help="Inspect PNG chunks and embedded PixLocket metadata.")
    inspect_cmd.add_argument("image", type=Path)
    inspect_cmd.add_argument("--json", action="store_true", help="Output JSON.")

    embed = sub.add_parser("embed", help="Embed an HTML file into a PNG iTXt chunk.")
    embed.add_argument("--image", required=True, type=Path, help="Input PNG image.")
    embed.add_argument("--html", required=True, type=Path, help="HTML source to embed.")
    embed.add_argument("--output", required=True, type=Path, help="Output PNG path.")
    embed.add_argument(
        "--raw-metadata",
        action="store_true",
        help="Store plain HTML in iTXt without the dual-nature polyglot rename wrapper.",
    )

    bundle = sub.add_parser("bundle", help="Bundle a codebase folder or ZIP + PNG into a polyglot PNG.")
    bundle.add_argument("--image", required=True, type=Path, help="Input PNG image.")
    bundle.add_argument("--source", required=True, type=Path, help="Path to a .zip archive or project directory.")
    bundle.add_argument("--entry", default=None, help="Optional entry HTML path inside the codebase.")
    bundle.add_argument("--output", required=True, type=Path, help="Output PNG path.")

    extract = sub.add_parser("extract", help="Extract embedded HTML source from a PNG.")
    extract.add_argument("--image", required=True, type=Path, help="PNG containing PixLocket metadata.")
    extract.add_argument("--output", required=True, type=Path, help="Output HTML path.")

    tpl = sub.add_parser("template", help="Render one of the built-in HTML5 templates.")
    tpl.add_argument("--id", default="love-letter", choices=[t["id"] for t in list_templates()])
    tpl.add_argument("--title", default=None, help="Optional title/headline override.")
    tpl.add_argument("--output", required=True, type=Path)

    game = sub.add_parser("game", help="Generate the standalone Breakout HTML game.")
    game.add_argument("--title", default="Starfall Breakout")
    game.add_argument("--output", required=True, type=Path)
    return parser


def _read_dir_to_files(directory: Path) -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    for item in sorted(directory.rglob("*")):
        if item.is_file():
            rel = item.relative_to(directory).as_posix()
            files[rel] = item.read_bytes()
    return files


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "validate":
            info = validate_png(args.image.read_bytes())
            print("Valid PNG")
            for key, value in info.items():
                print(f"{key}: {value}")
        elif args.command == "inspect":
            report = inspect_png(args.image.read_bytes())
            if args.json:
                print(json.dumps(report, indent=2))
            else:
                print(
                    f"PNG {report['width']}x{report['height']} ({report['color_label']}), "
                    f"{report['file_bytes']} bytes, {report['chunk_count']} chunks"
                )
                for chunk in report["chunks"]:
                    print(
                        f"  [{chunk['index']}] {chunk['type']} @ {chunk['offset']} "
                        f"({chunk['length']} B, {chunk['crc']}) — {chunk['summary']}"
                    )
        elif args.command == "embed":
            png = args.image.read_bytes()
            html = args.html.read_text(encoding="utf-8")
            result = embed_html_source(png, html, polyglot=not args.raw_metadata)
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_bytes(result)
            mode = "metadata-only" if args.raw_metadata else "dual-nature polyglot"
            print(f"Embedded {len(html.encode('utf-8'))} UTF-8 bytes ({mode}): {args.output}")
        elif args.command == "bundle":
            png = args.image.read_bytes()
            src_path: Path = args.source
            if src_path.is_dir():
                files = _read_dir_to_files(src_path)
            else:
                files = read_zip_to_files(src_path.read_bytes())
            bundled = bundle_codebase(files, entry_path=args.entry)
            result = embed_html_source(png, bundled.html, polyglot=True)
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_bytes(result)
            print(
                f"Bundled {bundled.total_files} file(s) (entry: {bundled.entry_path}) "
                f"into polyglot PNG: {args.output}"
            )
        elif args.command == "extract":
            source = extract_html_source(args.image.read_bytes())
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(source, encoding="utf-8")
            print(f"Extracted {len(source.encode('utf-8'))} UTF-8 bytes: {args.output}")
        elif args.command == "template":
            vals = {"title": args.title, "headline": args.title} if args.title else {}
            source = render_template(args.id, vals)
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(source, encoding="utf-8")
            print(f"Rendered template '{args.id}': {args.output}")
        elif args.command == "game":
            source = render_template("breakout", {"title": args.title})
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(source, encoding="utf-8")
            print(f"Generated standalone HTML game: {args.output}")
        return 0
    except (OSError, PNGError, BundlerError, UnicodeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
