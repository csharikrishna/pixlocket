"""Backward-compatible wrapper around PixLocket's template engine."""

from __future__ import annotations

from src.templates import render_template


def generate_game_html(title: str = "Starfall Breakout") -> str:
    """Create a standalone, offline Breakout game document."""
    return render_template("breakout", {"title": title})
