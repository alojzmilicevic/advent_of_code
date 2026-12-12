# Advent of Code Input Download Guide

## Overview

The CLI now supports automatically downloading input files from adventofcode.com using your session cookie.

## Quick Start

### 1. Setup Your Session Cookie (One-time)

```bash
aoc --setup
```

This first tries to read the cookie from your browser, and otherwise prompts you to paste it. It is saved to `.aoc_session` (this file is in `.gitignore` to keep it private).

Automatic lookup works for:
- **Firefox** on Windows, macOS and Linux (log in to adventofcode.com in Firefox first)
- **Chrome, Arc, Brave and Edge** on macOS only (any profile; macOS asks once to let `security` read the browser's "Safe Storage" Keychain item, choose *Always Allow*)

Chrome and Edge on Windows encrypt their cookies so other programs can't read them. With those browsers, paste the cookie by hand (see step 2).

### 2. Get Your Session Cookie

1. Log in to https://adventofcode.com
2. Open browser developer tools (F12)
3. Go to the **Application** (Chrome) or **Storage** (Firefox) tab
4. Navigate to **Cookies** in the left sidebar
5. Click on `https://adventofcode.com`
6. Find the cookie named `session`
7. Copy its **Value** (a long hexadecimal string)

### 3. Download Input

Once your session cookie is configured, you can download inputs:

```bash
# Download input for the latest day (auto-detects based on your folders)
aoc -d

# Download input for day 5 (latest year)
aoc -d 5

# Download input for year 2024, day 5
aoc -d 2024 5
```

## Alternative: Environment Variable

Instead of using `--setup`, you can set an environment variable:

**Windows (PowerShell):**
```powershell
$env:AOC_SESSION = "your_session_cookie_here"
```

**Windows (CMD):**
```cmd
set AOC_SESSION=your_session_cookie_here
```

**Linux/Mac:**
```bash
export AOC_SESSION=your_session_cookie_here
```

## Automatic Download When Creating New Day

When you create a new day with `aoc --next`, the CLI will automatically attempt to download the input file if your session cookie is configured. If it fails or you haven't set up the cookie, it will create an empty `inputs/input.txt` file instead.

## File Locations

- **Session cookie file:** `.aoc_session` (in project root)
- **Downloaded inputs:** `years/{YEAR}/{DAY}/inputs/input.txt`

## Troubleshooting

### "No session cookie found"
Run `aoc --setup` to configure your session cookie.

### "Day X not found for year Y"
The puzzle might not be released yet. Puzzles are released at midnight EST (UTC-5).

### "Invalid session cookie"
Your session cookie may have expired. Log in to Advent of Code again and update your cookie with `aoc --setup`.

## Security Note

⚠️ **Never commit your `.aoc_session` file to git!** This file contains your private session cookie and is already in `.gitignore`.

