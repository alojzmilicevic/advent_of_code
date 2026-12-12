"""Everything that talks to adventofcode.com, and the session cookie it needs."""

from __future__ import annotations

import html
import os
import re
import urllib.error
import urllib.request
from pathlib import Path

from common.layout import Layout, repo

BASE_URL = "https://adventofcode.com"
USER_AGENT = "advent-of-code-cli by github.com/alojzmilicevic/advent_of_code"

COOKIE_HELP = """To get your session cookie:
  1. Log in to https://adventofcode.com
  2. Open browser developer tools (F12)
  3. Go to Application/Storage > Cookies
  4. Copy the value of the 'session' cookie"""


class AocError(Exception):
    """A request to adventofcode.com failed; the message says why."""


def session_cookie(layout: Layout = repo) -> str | None:
    """The session cookie from $AOC_SESSION or the .aoc_session file."""
    session = os.environ.get("AOC_SESSION")
    if session:
        return session.strip()
    if layout.session_file.exists():
        return layout.session_file.read_text(encoding="utf-8").strip() or None
    return None


def save_session_cookie(value: str, layout: Layout = repo) -> Path:
    layout.session_file.write_text(value.strip(), encoding="utf-8")
    return layout.session_file


def fetch_input(year: int, day: int, layout: Layout = repo) -> str:
    """The puzzle input of a day. Needs a session cookie."""
    session = session_cookie(layout)
    if not session:
        raise AocError("No session cookie found. Run 'aoc setup' first.")
    return _get(f"/{year}/day/{day}/input", session)


def fetch_title(year: int, day: int, layout: Layout = repo) -> str | None:
    """The puzzle title, from '<h2>--- Day 1: Title ---</h2>', or None."""
    page = _get(f"/{year}/day/{day}", session_cookie(layout))
    match = re.search(r"<h2>--- Day \d+: (.+?) ---</h2>", page)
    return html.unescape(match.group(1)) if match else None


def _get(path: str, session: str | None = None) -> str:
    request = urllib.request.Request(
        BASE_URL + path, headers={"User-Agent": USER_AGENT}
    )
    if session:
        request.add_header("Cookie", f"session={session}")
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        raise AocError(_http_error_message(e.code, e.reason)) from e
    except urllib.error.URLError as e:
        raise AocError(f"Could not connect to adventofcode.com: {e.reason}") from e


def _http_error_message(code: int, reason: str) -> str:
    if code == 404:
        return "Not found (404): the puzzle is probably not unlocked yet."
    if code == 400:
        return "Bad request (400): the session cookie is probably invalid or expired."
    if code >= 500:
        return f"adventofcode.com had a server error ({code}). Try again later."
    return f"HTTP {code}: {reason}"
