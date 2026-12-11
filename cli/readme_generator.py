import ast
import re
from glob import glob
from pathlib import Path
from cli.metadata import get_metadata
from cli.constants import SOLUTION_FILENAME, OLD_PART1_FILENAME, OLD_PART2_FILENAME

# Get project root (parent of cli/)
PROJECT_ROOT = Path(__file__).parent.parent


def write_table_row(first: str, second: str, third: str, f):
    f.write("|" + first + "|" + second + "|" + third + "|\n")


def create_url(idx, day_meta, y):
    url = "https://adventofcode.com/"
    # day_meta is a Day object with .name and .emoji attributes
    return "[{day}]({url}{year}/day/{index}) {emoji}".format(
        day=day_meta.name, year=y, index=str(idx), emoji=day_meta.emoji, url=url
    )


def get_files(day, y):
    # Look for solution.py first, fallback to old part1.py/part2.py structure
    day_path = PROJECT_ROOT / "years" / str(y) / str(day)
    solution_file = day_path / SOLUTION_FILENAME

    if solution_file.exists():
        # New structure: single solution.py with both parts
        return [f"{day}/{SOLUTION_FILENAME}"]
    else:
        # Old structure: separate part1.py and part2.py files
        pattern = day_path / "part[12].py"
        raw_files = glob(str(pattern))
        # Return relative paths from year folder for links
        a = [f"{day}/" + Path(x).name for x in raw_files]
        return sorted(a)


TAGS_RE = re.compile(r"^#\s*tags:\s*(.*)$", re.IGNORECASE | re.MULTILINE)


def get_tags(day_path) -> str:
    """Tags from a '# tags: bfs, dp' line in solution.py, or ''."""
    solution_file = day_path / SOLUTION_FILENAME
    if not solution_file.exists():
        return ""
    match = TAGS_RE.search(solution_file.read_text(encoding="utf-8"))
    if not match:
        return ""
    return ", ".join(t.strip() for t in match.group(1).split(",") if t.strip())


def is_stub(func) -> bool:
    """A part that only does `return None` or `pass` (docstrings/comments ignored)."""
    body = [
        s for s in func.body
        if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant))
    ]
    if len(body) != 1:
        return False
    s = body[0]
    if isinstance(s, ast.Pass):
        return True
    return isinstance(s, ast.Return) and (
        s.value is None or (isinstance(s.value, ast.Constant) and s.value.value is None)
    )


def count_stars(day_path, files) -> int:
    """Parts with a real implementation: 0, 1 or 2."""
    solution_file = day_path / SOLUTION_FILENAME
    if not solution_file.exists():
        return len(files)  # old part1.py / part2.py layout
    try:
        tree = ast.parse(solution_file.read_text(encoding="utf-8"))
    except SyntaxError:
        return 0
    parts = {
        node.name: node
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef) and node.name in ("part1", "part2")
    }
    return sum(1 for f in parts.values() if not is_stub(f))


def main(target_year=None):
    """Generate README files for all years or a specific year."""
    years_dir = PROJECT_ROOT / "years"

    if target_year:
        years = [target_year]
    else:
        year_folders = [
            d for d in years_dir.iterdir() if d.is_dir() and d.name.isdigit()
        ]
        years = sorted([int(d.name) for d in year_folders])

    print(f"Generating README files for years: {years}")

    for year in years:
        # Skip years without metadata
        metadata = get_metadata(year)
        if metadata is None:
            print(f"  Skipping {year} (no metadata.json)")
            continue

        readme_path = years_dir / str(year) / "README.md"
        year_path = years_dir / str(year)
        day_folders = [
            d for d in year_path.iterdir() if d.is_dir() and d.name.isdigit()
        ]
        directories = sorted([int(d.name) for d in day_folders])

        rows = []
        total_stars = 0
        for day_idx in directories:
            day_str = str(day_idx)
            files = get_files(day_str, year)

            # Skip days without metadata entry (keys are integers)
            if day_idx not in metadata:
                print(f"    Skipping day {day_idx} (no metadata entry)")
                continue

            file_links = ""
            if len(files) == 1:
                file_links = "[Part 1 & 2]({file})".format(file=files[0])
            if len(files) == 2:
                for i, file in enumerate(files):
                    if i > 0:
                        file_links += " - "
                    file_links += "[Part {p}]({file})".format(file=files[i], p=i + 1)

            day_path = year_path / day_str
            stars = count_stars(day_path, files)
            total_stars += stars
            rows.append(
                (
                    day_str,
                    create_url(day_str, metadata[day_idx], year),
                    "⭐" * stars,
                    file_links,
                    get_tags(day_path),
                )
            )

        f = open(readme_path, "w", encoding="utf-8", newline="\n")

        # File header
        f.write(f"# 🎄 🎅 Advent of code {year} 🎅 🎄\n")
        f.write(f"My Advent of Code (Season {year}) solutions written in Python 😀\n\n")
        f.write(f"**{len(rows)} days · {total_stars} ⭐**\n\n")

        # Table
        f.write("|#|Problem ☃|Stars|Solution ❄|Tags|\n")
        f.write("|---|-------------|:---:|:-------------:|---|\n")
        for row in rows:
            f.write("|" + "|".join(row) + "|\n")

        f.close()
        print(f"  Generated years/{year}/README.md")

    update_root_readme(years_dir)
    print("\nREADME generation complete!")


YEARS_START = "<!-- years:start -->"
YEARS_END = "<!-- years:end -->"


def count_days(year_path):
    """Days in a year that have a solution file."""
    return sum(
        1
        for d in year_path.iterdir()
        if d.is_dir() and d.name.isdigit() and get_files(d.name, year_path.name)
    )


def update_root_readme(years_dir):
    """Rewrite the years table in the root README, between the years markers."""
    readme_path = PROJECT_ROOT / "README.md"
    text = readme_path.read_text(encoding="utf-8")
    if YEARS_START not in text or YEARS_END not in text:
        print(f"  Skipping README.md (no {YEARS_START} / {YEARS_END} markers)")
        return

    years = sorted(
        (int(d.name) for d in years_dir.iterdir() if d.is_dir() and d.name.isdigit()),
        reverse=True,
    )
    rows = ["| Year | Days solved | Solutions |", "|------|:-----------:|-----------|"]
    for year in years:
        days = count_days(years_dir / str(year))
        rows.append(f"| {year} | {days} | [years/{year}](years/{year}/README.md) |")

    before, rest = text.split(YEARS_START, 1)
    _, after = rest.split(YEARS_END, 1)
    table = "\n".join(rows)
    readme_path.write_text(
        f"{before}{YEARS_START}\n{table}\n{YEARS_END}{after}", encoding="utf-8", newline="\n"
    )
    print("  Updated README.md years table")


if __name__ == "__main__":
    main()
