"""
Download input files from Advent of Code website.
"""

import os
import sys
import urllib.error
import urllib.request
from pathlib import Path


def get_session_cookie():
    """
    Get the session cookie from environment variable or config file.

    Returns:
        str: The session cookie value or None if not found
    """
    # Try environment variable first
    session = os.environ.get("AOC_SESSION")
    if session:
        return session

    # Try reading from config file in project root
    config_file = Path(__file__).parent.parent / ".aoc_session"
    if config_file.exists():
        return config_file.read_text(encoding="utf-8").strip()

    return None


def download_input(year, day, output_path=None):
    """
    Download input file from Advent of Code for a specific year and day.

    Args:
        year (int): The year (e.g., 2025)
        day (int): The day (1-25)
        output_path (Path, optional): Where to save the file. If None, returns content.

    Returns:
        str: The input content if output_path is None
        bool: True if successfully saved, False otherwise
    """
    session = get_session_cookie()
    if not session:
        print("Error: No session cookie found!")
        print("Please set one of the following:")
        print("  1. Environment variable: AOC_SESSION=your_session_cookie")
        print("  2. Create file: .aoc_session in project root with your session cookie")
        print("\nTo get your session cookie:")
        print("  1. Log in to https://adventofcode.com")
        print("  2. Open browser developer tools (F12)")
        print("  3. Go to Application/Storage > Cookies")
        print("  4. Copy the value of the 'session' cookie")
        return False

    url = f"https://adventofcode.com/{year}/day/{day}/input"

    try:
        # Create request with session cookie
        req = urllib.request.Request(url)
        req.add_header("Cookie", f"session={session}")
        req.add_header(
            "User-Agent",
            "advent-of-code-cli by github.com/alojzmilicevic/advent_of_code",
        )

        # Download the input
        with urllib.request.urlopen(req) as response:
            content = response.read().decode("utf-8")

            if output_path:
                # Save to file
                output_path = Path(output_path)
                output_path.parent.mkdir(parents=True, exist_ok=True)
                # newline="\n" keeps LF endings (Windows would otherwise write CRLF)
                with open(output_path, "w", encoding="utf-8", newline="\n") as f:
                    f.write(content)
                return True
            else:
                # Return content
                return content

    except urllib.error.HTTPError as e:
        if e.code == 404:
            print(
                f"Error: Day {day} not found for year {year}. It might not be released yet."
            )
        elif e.code == 400:
            print("Error: Invalid session cookie or request.")
        elif e.code == 500:
            print("Error: Server error. The puzzle might not be available yet.")
        else:
            print(f"Error: HTTP {e.code} - {e.reason}")
        return False
    except urllib.error.URLError as e:
        print(f"Error: Could not connect to adventofcode.com - {e.reason}")
        return False
    except Exception as e:
        print(f"Error: {e!s}")
        return False


def get_browser_cookie():
    """
    Try to get the AoC session cookie from browser cookie stores.
    Firefox works on Windows, macOS and Linux. Chrome is only tried on macOS:
    Chrome and Edge on Windows encrypt cookie values (app-bound encryption),
    so they can't be read from the database file.

    Returns:
        str: The session cookie value or None if not found
    """
    if sys.platform == "darwin":
        value = _get_mac_chromium_cookie()
        if value:
            return value

    # Firefox stores cookie values unencrypted on every platform
    for profiles_dir in _firefox_profile_dirs():
        if not profiles_dir.exists():
            continue
        # Most recently used profile first
        cookie_files = sorted(
            profiles_dir.glob("*/cookies.sqlite"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        for cookie_file in cookie_files:
            value = _query_cookie_db(
                cookie_file,
                "SELECT value FROM moz_cookies WHERE host = '.adventofcode.com' AND name = 'session'",
            )
            if value:
                return value

    # Safari uses a binary format that's more complex to parse, skip for now
    return None


# Chromium browsers on macOS: (data folder, Keychain item holding the cookie key)
_MAC_CHROMIUM_BROWSERS = [
    ("Google/Chrome", "Chrome Safe Storage"),
    ("Arc/User Data", "Arc Safe Storage"),
    ("BraveSoftware/Brave-Browser", "Brave Safe Storage"),
    ("Microsoft Edge", "Microsoft Edge Safe Storage"),
]


def _get_mac_chromium_cookie():
    """
    Read and decrypt the AoC session cookie from Chrome-based browsers on macOS.
    Every profile is checked (not just Default), most recently used first.
    """
    support = Path.home() / "Library/Application Support"
    for folder, keychain_name in _MAC_CHROMIUM_BROWSERS:
        cookie_files = sorted(
            (support / folder).glob("*/Cookies"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        for cookie_file in cookie_files:
            encrypted = _query_cookie_db(
                cookie_file,
                "SELECT encrypted_value FROM cookies WHERE host_key = '.adventofcode.com' AND name = 'session'",
            )
            if not encrypted:
                continue
            db_version = _query_cookie_db(
                cookie_file, "SELECT value FROM meta WHERE key = 'version'"
            )
            value = _decrypt_mac_chromium_value(
                encrypted, keychain_name, int(db_version or 0)
            )
            if value:
                return value
    return None


def _decrypt_mac_chromium_value(encrypted, keychain_name, db_version):
    """
    Decrypt a 'v10' Chromium cookie value on macOS.
    The key is derived from a password in the login Keychain (macOS may ask you to allow access),
    then the value is AES-128-CBC encrypted. Uses the built-in `security` and `openssl` tools,
    so no extra Python packages are needed.
    """
    import hashlib
    import subprocess

    if not encrypted.startswith(b"v10"):
        return None
    try:
        password = subprocess.run(
            ["security", "find-generic-password", "-w", "-s", keychain_name],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        key = hashlib.pbkdf2_hmac("sha1", password.encode(), b"saltysalt", 1003, 16)
        plain = subprocess.run(
            ["openssl", "enc", "-d", "-aes-128-cbc", "-K", key.hex(), "-iv", "20" * 16],
            input=encrypted[3:],
            capture_output=True,
            check=True,
        ).stdout
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None
    # Since cookie DB version 24, the value starts with a SHA-256 hash of the cookie's domain
    if db_version >= 24:
        plain = plain[32:]
    return plain.decode("utf-8", errors="ignore").strip() or None


def _firefox_profile_dirs():
    """Folders that hold Firefox profiles on this platform."""
    home = Path.home()
    if sys.platform == "win32":
        dirs = []
        for env in ("APPDATA", "LOCALAPPDATA"):
            base = os.environ.get(env)
            if base:
                dirs.append(Path(base) / "Mozilla" / "Firefox" / "Profiles")
        # Microsoft Store version of Firefox
        local = os.environ.get("LOCALAPPDATA")
        if local:
            packages = Path(local) / "Packages"
            if packages.exists():
                for pkg in packages.glob("Mozilla.Firefox_*"):
                    dirs.append(
                        pkg
                        / "LocalCache"
                        / "Roaming"
                        / "Mozilla"
                        / "Firefox"
                        / "Profiles"
                    )
        return dirs
    if sys.platform == "darwin":
        return [home / "Library/Application Support/Firefox/Profiles"]
    return [home / ".mozilla/firefox", home / "snap/firefox/common/.mozilla/firefox"]


def _query_cookie_db(db_path, query):
    """
    Run a query against a copy of a browser cookie database.
    The browser keeps the file locked (and recent writes in the -wal file),
    so copy both into a temp folder before opening.
    """
    import shutil
    import sqlite3
    import tempfile

    db_path = Path(db_path)
    if not db_path.exists():
        return None

    try:
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_db = Path(tmp_dir) / db_path.name
            shutil.copy2(db_path, tmp_db)
            for suffix in ("-wal", "-shm"):
                extra = db_path.with_name(db_path.name + suffix)
                if extra.exists():
                    shutil.copy2(extra, tmp_db.with_name(tmp_db.name + suffix))

            conn = sqlite3.connect(tmp_db)
            try:
                row = conn.execute(query).fetchone()
            finally:
                conn.close()
            if row and row[0]:
                return row[0]
    except Exception:
        pass
    return None


def setup_session_cookie():
    """
    Interactive setup to save session cookie to config file.
    Tries to auto-fetch from browser first.
    """
    print("Session Cookie Setup")
    print("=" * 50)

    # Try to auto-fetch from browser
    print("\nAttempting to fetch cookie from browser...")
    browser_cookie = get_browser_cookie()

    if browser_cookie:
        print("✓ Found session cookie in browser!")
        config_file = Path(__file__).parent.parent / ".aoc_session"
        config_file.write_text(browser_cookie, encoding="utf-8")
        print(f"✓ Session cookie saved to {config_file}")
        return True

    print("Could not auto-fetch cookie from browser.")
    print("\nTo get your session cookie manually:")
    print("  1. Log in to https://adventofcode.com")
    print("  2. Open browser developer tools (F12)")
    print("  3. Go to Application/Storage > Cookies")
    print("  4. Copy the value of the 'session' cookie")
    print("\n" + "=" * 50)

    session = input("\nPaste your session cookie here: ").strip()

    if not session:
        print("Error: No session cookie provided.")
        return False

    # Save to config file
    config_file = Path(__file__).parent.parent / ".aoc_session"
    config_file.write_text(session, encoding="utf-8")
    print(f"\n✓ Session cookie saved to {config_file}")
    print("Note: This file is in .gitignore to keep your session private.")

    return True


if __name__ == "__main__":
    # Test download
    import sys

    if len(sys.argv) >= 3:
        year = int(sys.argv[1])
        day = int(sys.argv[2])
        content = download_input(year, day)
        if content:
            print(content)
    else:
        print("Usage: python aoc_downloader.py <year> <day>")
