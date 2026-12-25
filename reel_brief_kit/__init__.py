"""Reel Brief Kit: deterministic short-form video briefs."""

from .core import Brief, BriefError, build_plan, render_markdown

__all__ = ["Brief", "BriefError", "build_plan", "render_markdown"]
__version__ = "0.1.0"
