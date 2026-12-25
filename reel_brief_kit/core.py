"""Core brief validation and generation logic for Reel Brief Kit.

The module is intentionally dependency-free and deterministic: the same
brief always produces the same shot list, caption, and client reply, so
output can be reviewed, diffed, and tested like any other source file.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

SUPPORTED_STYLES = ("selfie-vlog", "studio", "ugc", "product-demo")
MIN_DURATION_SECONDS = 10
MAX_DURATION_SECONDS = 180

_REQUIRED_FIELDS = ("creator_name", "service", "audience", "hook", "magic_moment", "cta")
_OPTIONAL_FIELDS = ("style", "language", "duration_seconds", "location", "contact", "hashtags")
_KNOWN_FIELDS = frozenset(_REQUIRED_FIELDS + _OPTIONAL_FIELDS)

# (scene name, share of total duration, purpose, prompt template)
_SCENE_PLAN = (
    (
        "Hook",
        0.25,
        "Stop the scroll in the first seconds.",
        "{style} opening shot. {creator_name} looks into the camera and says: \"{hook}\"",
    ),
    (
        "Magic moment",
        0.25,
        "Show the transformation the viewer came for.",
        "Continuous action, no cutaway: {magic_moment}. Keep the same face, "
        "outfit, and lighting as the hook scene.",
    ),
    (
        "Showcase",
        0.30,
        "Prove the service works for the target audience.",
        "Show {service} in use for {audience}. Natural movement and "
        "expressions; let the result speak before any sales line.",
    ),
    (
        "Call to action",
        0.20,
        "Tell the viewer exactly what to do next.",
        "{creator_name} faces the camera and says: \"{cta}\" "
        "End on a clean, readable contact card.",
    ),
)


class BriefError(ValueError):
    """Raised when a brief is missing fields or holds invalid values."""


@dataclass(frozen=True)
class Brief:
    """A validated short-form video brief."""

    creator_name: str
    service: str
    audience: str
    hook: str
    magic_moment: str
    cta: str
    style: str = "selfie-vlog"
    language: str = "Hindi"
    duration_seconds: int = 36
    location: str = ""
    contact: str = ""
    hashtags: tuple[str, ...] = field(default_factory=tuple)

    @classmethod
    def from_dict(cls, data: Any) -> "Brief":
        if not isinstance(data, dict):
            raise BriefError("Brief must be a JSON object.")
        unknown = sorted(set(data) - _KNOWN_FIELDS)
        if unknown:
            raise BriefError(f"Unknown field(s): {', '.join(unknown)}.")
        values: dict[str, Any] = {}
        for name in _REQUIRED_FIELDS:
            values[name] = _require_text(data, name)
        style = _optional_text(data, "style", "selfie-vlog")
        if style not in SUPPORTED_STYLES:
            raise BriefError(
                f"style must be one of: {', '.join(SUPPORTED_STYLES)} (got {style!r})."
            )
        values["style"] = style
        values["language"] = _optional_text(data, "language", "Hindi")
        values["location"] = _optional_text(data, "location", "")
        values["contact"] = _optional_text(data, "contact", "")
        values["duration_seconds"] = _require_duration(data.get("duration_seconds", 36))
        values["hashtags"] = _require_hashtags(data.get("hashtags", []))
        return cls(**values)


def _require_text(data: dict[str, Any], name: str) -> str:
    value = data.get(name)
    if not isinstance(value, str) or not value.strip():
        raise BriefError(f"{name} is required and must be non-empty text.")
    return value.strip()


def _optional_text(data: dict[str, Any], name: str, default: str) -> str:
    value = data.get(name, default)
    if not isinstance(value, str):
        raise BriefError(f"{name} must be text.")
    return value.strip() or default


def _require_duration(value: Any) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise BriefError("duration_seconds must be a whole number.")
    if not MIN_DURATION_SECONDS <= value <= MAX_DURATION_SECONDS:
        raise BriefError(
            f"duration_seconds must be between {MIN_DURATION_SECONDS} "
            f"and {MAX_DURATION_SECONDS} (got {value})."
        )
    return value


def _require_hashtags(value: Any) -> tuple[str, ...]:
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise BriefError("hashtags must be a list of strings.")
    return tuple(normalize_hashtags(value))


def normalize_hashtags(raw: list[str]) -> list[str]:
    """Return clean, de-duplicated hashtags, each prefixed with '#'."""
    seen: set[str] = set()
    cleaned: list[str] = []
    for item in raw:
        tag = re.sub(r"[^0-9A-Za-z_]", "", item.lstrip("#").replace(" ", ""))
        if not tag or tag.lower() in seen:
            continue
        seen.add(tag.lower())
        cleaned.append(f"#{tag}")
    return cleaned


def scene_timings(duration_seconds: int) -> list[int]:
    """Split a duration across the four scenes; the parts sum exactly."""
    raw = [duration_seconds * share for _, share, _, _ in _SCENE_PLAN]
    timings = [max(1, int(value)) for value in raw]
    # Reconcile rounding on the longest scene so the total is exact.
    longest = max(range(len(timings)), key=lambda index: timings[index])
    timings[longest] += duration_seconds - sum(timings)
    return timings


def build_plan(brief: Brief) -> dict[str, Any]:
    """Build the full production plan for a validated brief."""
    timings = scene_timings(brief.duration_seconds)
    scenes = []
    start = 0
    for (name, _share, purpose, template), seconds in zip(_SCENE_PLAN, timings):
        prompt = template.format(
            style=brief.style,
            creator_name=brief.creator_name,
            service=brief.service,
            audience=brief.audience,
            hook=brief.hook,
            magic_moment=brief.magic_moment,
            cta=brief.cta,
        )
        if brief.location:
            prompt += f" Location: {brief.location}."
        prompt += f" Dialogue language: {brief.language}."
        scenes.append(
            {
                "name": name,
                "start_seconds": start,
                "end_seconds": start + seconds,
                "purpose": purpose,
                "prompt": prompt,
            }
        )
        start += seconds
    return {
        "creator_name": brief.creator_name,
        "service": brief.service,
        "audience": brief.audience,
        "style": brief.style,
        "language": brief.language,
        "duration_seconds": brief.duration_seconds,
        "scenes": scenes,
        "caption": build_caption(brief),
        "pinned_comment": (
            f"What should {brief.creator_name} create next? "
            f"Comment your idea, or message to get {brief.service} made for you."
        ),
        "client_reply": build_client_reply(brief),
    }


def build_caption(brief: Brief) -> str:
    lines = [brief.hook, "", f"{brief.service} — made for {brief.audience}.", brief.cta]
    if brief.contact:
        lines.append(brief.contact)
    if brief.hashtags:
        lines.extend(["", " ".join(brief.hashtags)])
    return "\n".join(lines)


def build_client_reply(brief: Brief) -> str:
    return (
        f"Hello! Yes, I can make {brief.service} for you. "
        "Please send one clear photo and tell me the style you want, "
        "and I will share the details and next steps."
    )


def render_markdown(plan: dict[str, Any]) -> str:
    """Render a plan as a reviewable Markdown document."""
    lines = [
        f"# Reel brief: {plan['service']}",
        "",
        f"- Creator: {plan['creator_name']}",
        f"- Audience: {plan['audience']}",
        f"- Style: {plan['style']}",
        f"- Language: {plan['language']}",
        f"- Duration: {plan['duration_seconds']} seconds",
        "",
        "## Shot list",
        "",
    ]
    for scene in plan["scenes"]:
        lines.extend(
            [
                f"### {scene['name']} ({scene['start_seconds']}–{scene['end_seconds']}s)",
                "",
                f"Purpose: {scene['purpose']}",
                "",
                scene["prompt"],
                "",
            ]
        )
    lines.extend(
        [
            "## Caption",
            "",
            plan["caption"],
            "",
            "## Pinned comment",
            "",
            plan["pinned_comment"],
            "",
            "## Client enquiry reply",
            "",
            plan["client_reply"],
            "",
        ]
    )
    return "\n".join(lines)
