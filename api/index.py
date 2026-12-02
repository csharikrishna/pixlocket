"""Vercel Serverless Function entrypoint re-exporting FastAPI app."""

from app import app

__all__ = ["app"]
