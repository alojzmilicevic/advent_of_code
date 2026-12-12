"""Read the adventofcode.com session cookie straight from a browser's cookie
store, so `aoc setup` can usually skip the copy-paste."""

import os
import sys
from pathlib import Path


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
