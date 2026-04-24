"""
Humanize academic paper text via BunnyScholar API to reduce AI detection scores.

Usage:
    python scripts/29_humanizer.py              # Full run (requires API_KEY)
    python scripts/29_humanizer.py --dry-run    # Parse-only, no API calls

The script:
1. Parses paper/main.tex and extracts body paragraphs (maketitle -> CRediT)
2. Protects LaTeX commands (citations, math, refs) with XPHX_ placeholders
3. Chunks text by complete sentences (<= 500 chars per chunk)
4. Calls BunnyScholar Humanizer API with isUltra=true
5. Restores placeholders and overwrites main.tex
"""

import re
import sys
import time
import json
from pathlib import Path

import requests

# ── Configuration ─────────────────────────────────────────────────
BASE_DIR = Path("/Users/leida/Cline/social_media_paper_3")
TEX_FILE = BASE_DIR / "paper" / "main.tex"
API_URL = "https://bunnyscholar.cn/api/open/humanizer"
API_KEY = "sk-xKAzvYLuB3-JLjuXKcQNn4kbT4Eivvdu"
MAX_CHUNK_CHARS = 500
MIN_CHUNK_CHARS = 20
REQUEST_DELAY = 2  # seconds between API calls
DRY_RUN = "--dry-run" in sys.argv

PLACEHOLDER_PREFIX = "XPHX"  # for detection in output
# Bracket-style placeholders that the API reliably preserves
# Format: [C001] for citations, [M001] for math, [R001] for refs, [L001] for labels, [X001] for misc

# Environments to skip entirely (preserve verbatim)
SKIP_ENVS = {
    "table", "table*", "tabular", "threeparttable", "tablenotes",
    "figure", "figure*",
    "equation", "align",
    "highlights", "keywords",
}

# ── personalTerms whitelist ───────────────────────────────────────
PERSONAL_TERMS = [
    # Statistical/econometric terms
    "difference-in-differences", "DiD", "regression discontinuity",
    "pre-trend", "parallel trends", "event study", "fixed effects",
    "heteroscedasticity", "Bonferroni", "Holm-Bonferroni",
    "quasi-Poisson", "randomization inference", "clustered standard errors",
    "coefficient", "p-value", "confidence interval", "odds ratio",
    "OLS", "IV", "FARS", "NHTSA", "NOAA",
    "pre-post", "pre-period", "post-period", "pre-treatment",
    "post-transition", "pre-transition",
    # DST-specific terms
    "Daylight Saving Time", "DST", "spring-forward", "fall-back",
    "clock shift", "circadian", "sleep deprivation",
    "clock change", "spring transition", "fall transition",
    # Geographic/institutional
    "Tempe", "Arizona", "Hawaii", "Uniform Time Act",
    "Fatality Analysis Reporting System",
    "NYC", "OpenData", "Socrata",
    "New York City", "Chicago", "Los Angeles", "Seattle", "Boston", "Denver",
    "Great Britain", "New Zealand", "Finland", "Spain", "Florida",
    # Paper-specific technical terms
    "bandwidth", "leave-one-out", "placebo test", "pre-specification",
    "triple-difference", "log specification", "crash rate",
    "city-day", "city-year", "state-day",
    "AM", "PM", "UTC",
    "incidence rate ratio",
    "day-of-week", "fixed effect",
    # Statistical notation in text
    "et al",
    "Energy Policy Act", "Sunshine Protection Act",
    "American Academy of Sleep Medicine",
    "European Commission",
    # Method names
    "propensity score matching", "synthetic control",
    "doubly robust estimation",
]


# ── LaTeX Parser ──────────────────────────────────────────────────

def find_body_region(lines: list[str]) -> tuple[int, int]:
    """Find line indices for body region: after \\maketitle to before \\section*{CRediT}."""
    body_start = None
    body_end = None
    for i, line in enumerate(lines):
        if line.strip() == r"\maketitle":
            body_start = i + 1  # start processing from line after \maketitle
        if r"\section*{CRediT" in line:
            body_end = i  # stop before this line
            break
    if body_start is None:
        raise ValueError("Could not find \\maketitle in the document")
    if body_end is None:
        raise ValueError("Could not find \\section*{CRediT...} in the document")
    return body_start, body_end


def parse_body(lines: list[str], body_start: int, body_end: int) -> list[dict]:
    """
    Parse body region into segments.
    Returns list of dicts: {line_idx, text, is_prose, original_lines (list of int)}

    Uses a state machine to track environment depth.
    Prose lines (outside skipped environments, not structural) get is_prose=True.
    """
    segments = []
    env_stack = []  # stack of currently open skipped environments

    # Patterns for structural lines to skip
    structural_patterns = [
        re.compile(r"^\s*\\section\*?\{"),
        re.compile(r"^\s*\\subsection\*?\{"),
        re.compile(r"^\s*\\subsubsection\*?\{"),
        re.compile(r"^\s*\\label\{"),
        re.compile(r"^\s*\\centering\s*$"),
        re.compile(r"^\s*\\FloatBarrier\s*$"),
        re.compile(r"^\s*\\maketitle\s*$"),
        re.compile(r"^\s*\\input\{"),
        re.compile(r"^\s*\\includegraphics"),
        re.compile(r"^\s*\\caption"),
        re.compile(r"^\s*\\resizebox"),
        re.compile(r"^\s*$"),  # blank lines
        re.compile(r"^\s*%"),  # comment lines
        re.compile(r"^\s*\\begin\{"),
        re.compile(r"^\s*\\end\{"),
        re.compile(r"^\s*\\toprule"),
        re.compile(r"^\s*\\midrule"),
        re.compile(r"^\s*\\bottomrule"),
        re.compile(r"^\s*\\addlinespace"),
        re.compile(r"^\s*\\rowcolor"),
        re.compile(r"^\s*\\cmidrule"),
        re.compile(r"^\s*\\textbf\{.*\}\s*&"),  # table header cells
        re.compile(r"^\s*\\multicolumn"),
        re.compile(r"^\s*\\quad\s"),  # table data rows starting with \quad
        re.compile(r"^\s*\\item\["),  # \item with optional label
        re.compile(r"^\s*\\def\\"),
        re.compile(r"^\s*\\let\\"),
        re.compile(r"^\s*\\short"),  # \shorttitle, \shortauthors
        re.compile(r"^\s*\\usetikzlibrary"),
        re.compile(r"^\s*\\definecolor"),
        re.compile(r"^\s*\\cellcolor"),
    ]

    # Track begin/end of environments
    begin_env_re = re.compile(r"\\begin\{([^}]+)\}")
    end_env_re = re.compile(r"\\end\{([^}]+)\}")

    # Collect consecutive prose lines into paragraph segments
    current_prose_lines = []
    current_prose_indices = []

    def flush_prose():
        """Flush accumulated prose lines into a segment."""
        if current_prose_lines:
            text = "\n".join(current_prose_lines)
            segments.append({
                "line_idx": current_prose_indices[0],
                "text": text,
                "is_prose": True,
                "original_lines": list(current_prose_indices),
            })
            current_prose_lines.clear()
            current_prose_indices.clear()

    for i in range(body_start, body_end):
        line = lines[i]

        # Check for environment begin/end
        begin_match = begin_env_re.search(line)
        end_match = end_env_re.search(line)

        if begin_match:
            env_name = begin_match.group(1)
            if env_name in SKIP_ENVS or env_stack:
                # Entering a skipped env or nested inside one
                flush_prose()
                env_stack.append(env_name)
                segments.append({
                    "line_idx": i,
                    "text": line,
                    "is_prose": False,
                    "original_lines": [i],
                })
                continue

        if end_match:
            env_name = end_match.group(1)
            if env_stack and env_stack[-1] == env_name:
                env_stack.pop()
                segments.append({
                    "line_idx": i,
                    "text": line,
                    "is_prose": False,
                    "original_lines": [i],
                })
                continue

        # If inside a skipped environment, pass through verbatim
        if env_stack:
            segments.append({
                "line_idx": i,
                "text": line,
                "is_prose": False,
                "original_lines": [i],
            })
            continue

        # Check if structural line
        is_structural = False
        for pat in structural_patterns:
            if pat.match(line):
                is_structural = True
                break

        if is_structural:
            flush_prose()
            segments.append({
                "line_idx": i,
                "text": line,
                "is_prose": False,
                "original_lines": [i],
            })
        else:
            # It's a prose line
            current_prose_lines.append(line)
            current_prose_indices.append(i)

    flush_prose()
    return segments


# ── Placeholder System ────────────────────────────────────────────

def protect_latex(text: str) -> tuple[str, dict]:
    """
    Replace LaTeX commands with number-only bracket placeholders that the API
    preserves without modification (no case changes).
    Returns (protected_text, mapping_dict).

    Number ranges: citations=100+, math=200+, refs=300+, labels=400+, cmd=500+
    Format: [101], [202], [301], etc.
    """
    mapping = {}
    counter = {"cite": 100, "math": 200, "ref": 300, "label": 400, "cmd": 500}

    def make_placeholder(category: str) -> str:
        counter[category] += 1
        token = f"[{counter[category]}]"
        return token

    # 1. Citations: \citet{...}, \citep{...}, \cite{...}
    def replace_cite(m):
        token = make_placeholder("cite")
        mapping[token] = m.group(0)
        return token

    text = re.sub(r"\\cite[tp]?\{[^}]+\}", replace_cite, text)

    # 2. Inline math: $...$ (non-greedy, single-line)
    # Handle escaped \$ by negative lookbehind
    def replace_math(m):
        token = make_placeholder("math")
        mapping[token] = m.group(0)
        return token

    text = re.sub(r"(?<!\\)\$(?!\$)(.+?)(?<!\\)\$", replace_math, text)

    # 3. Cross-references: \ref{...}, \eqref{...}
    def replace_ref(m):
        token = make_placeholder("ref")
        mapping[token] = m.group(0)
        return token

    text = re.sub(r"\\(?:eq)?ref\{[^}]+\}", replace_ref, text)

    # 4. Inline \label{...} (rare but possible)
    def replace_label(m):
        token = make_placeholder("label")
        mapping[token] = m.group(0)
        return token

    text = re.sub(r"\\label\{[^}]+\}", replace_label, text)

    # 5. Other LaTeX commands that might confuse the API
    def replace_cmd(m):
        token = make_placeholder("cmd")
        mapping[token] = m.group(0)
        return token

    # Protect tolerance/sloppy/emergencystretch prefix (just the command, not content)
    text = re.sub(r"\{\\tolerance=\d+\\emergencystretch=\d+em\s*", replace_cmd, text)
    text = re.sub(r"\{\\sloppy\s+", replace_cmd, text)
    # Protect \par}
    text = re.sub(r"\\par\}", replace_cmd, text)

    return text, mapping


def restore_placeholders(text: str, mapping: dict) -> str:
    """Restore all number-only bracket placeholders to their original LaTeX commands.

    Restores in multiple passes: CMD placeholders [5xx] first (they may
    contain other placeholders inside their stored values), then all others.
    Repeats until no more placeholders are found.
    """
    # First pass: restore CMD [5xx] placeholders which may embed others
    for token, original in mapping.items():
        if token.startswith("[5"):
            text = text.replace(token, original)
    # Second pass: restore all remaining placeholders
    for token, original in mapping.items():
        text = text.replace(token, original)
    # Safety: third pass in case of deeper nesting
    for token, original in mapping.items():
        text = text.replace(token, original)
    return text


# ── Sentence Chunking ─────────────────────────────────────────────

def split_long_sentence(sentence: str, max_chars: int) -> list[str]:
    """
    Split a sentence that exceeds max_chars at clause boundaries
    (semicolons, or commas before conjunctions).
    """
    if len(sentence) <= max_chars:
        return [sentence]

    # Try splitting at semicolons first
    parts = re.split(r";\s+", sentence)
    if len(parts) > 1:
        result = []
        current = parts[0]
        for part in parts[1:]:
            candidate = current + "; " + part
            if len(candidate) <= max_chars:
                current = candidate
            else:
                result.append(current + ";")
                current = part
        result.append(current)
        # Recursively handle any still-too-long parts
        final = []
        for r in result:
            if len(r) > max_chars:
                final.extend(split_long_sentence(r, max_chars))
            else:
                final.append(r)
        return final

    # Try splitting at commas before conjunctions or long comma clauses
    parts = re.split(r",\s+(?=and |but |or |which |where |while |though )", sentence)
    if len(parts) > 1:
        result = []
        current = parts[0]
        for part in parts[1:]:
            candidate = current + ", " + part
            if len(candidate) <= max_chars:
                current = candidate
            else:
                result.append(current + ",")
                current = part
        result.append(current)
        return result

    # Last resort: split at any comma
    parts = re.split(r",\s+", sentence)
    if len(parts) > 1:
        result = []
        current = parts[0]
        for part in parts[1:]:
            candidate = current + ", " + part
            if len(candidate) <= max_chars:
                current = candidate
            else:
                result.append(current + ",")
                current = part
        result.append(current)
        return result

    # Cannot split further -- return as-is
    return [sentence]


def chunk_by_sentences(text: str, max_chars: int = MAX_CHUNK_CHARS) -> list[str]:
    """
    Split text into chunks of complete sentences, each <= max_chars.
    Never breaks mid-sentence. Long sentences are split at clause boundaries.
    """
    # Split on sentence boundaries: period/question/exclamation followed by space+uppercase
    # or space+bracket placeholder (e.g., ". [C001]")
    # Also split on newlines (paragraph boundaries)
    sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z\[])", text)

    # Further split on newlines within sentences
    expanded = []
    for s in sentences:
        parts = s.split("\n")
        for p in parts:
            p = p.strip()
            if p:
                expanded.append(p)
    sentences = expanded

    # Split any sentences that are too long
    final_sentences = []
    for s in sentences:
        if len(s) > max_chars:
            final_sentences.extend(split_long_sentence(s, max_chars))
        else:
            final_sentences.append(s)
    sentences = final_sentences

    chunks = []
    current_chunk = ""

    for sentence in sentences:
        if not sentence.strip():
            continue

        if not current_chunk:
            current_chunk = sentence
        elif len(current_chunk) + 1 + len(sentence) <= max_chars:
            current_chunk += " " + sentence
        else:
            # Flush current chunk
            if current_chunk.strip():
                chunks.append(current_chunk.strip())
            current_chunk = sentence

    # Flush remaining
    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    return chunks


# ── API Integration ───────────────────────────────────────────────

def call_humanizer_api(text: str, personal_terms: list[str]) -> str | None:
    """
    Call BunnyScholar Humanizer API.
    Returns humanized text, original text on non-critical error, or None on 402 (stop).
    """
    if len(text.strip()) < MIN_CHUNK_CHARS:
        return text  # too short for API

    payload = {
        "text": text,
        "isUltra": True,
        "language": "en",
        "personalTerms": personal_terms,
    }
    headers = {
        "Content-Type": "application/json",
        "X-API-Key": API_KEY,
    }

    for attempt in range(5):
        try:
            resp = requests.post(API_URL, json=payload, headers=headers, timeout=60)
            if resp.status_code == 200:
                data = resp.json()
                # Response format: {"data": {"text": "..."}, "usage": {...}}
                if "data" in data and "text" in data["data"]:
                    return data["data"]["text"]
                elif "data" in data:
                    return data["data"]
                else:
                    print(f"  API error: {data}")
                    return text  # return original on API logic error
            elif resp.status_code == 429:
                wait = (attempt + 1) * 10
                print(f"  Rate limited (429). Waiting {wait}s...")
                time.sleep(wait)
                continue
            elif resp.status_code == 402:
                print("ERROR: Insufficient API balance (402). Saving progress and stopping.")
                return None  # signal to stop
            else:
                print(f"  HTTP {resp.status_code}: {resp.text[:200]}")
                return text
        except requests.exceptions.RequestException as e:
            print(f"  Network error: {e}. Retrying in 5s...")
            time.sleep(5)
            continue

    print("  Max retries exceeded. Keeping original text.")
    return text


# ── Rebuild TeX ───────────────────────────────────────────────────

def rebuild_tex(
    lines: list[str],
    segments: list[dict],
    body_start: int,
    body_end: int,
) -> str:
    """
    Rebuild the full TeX file, replacing prose segments with processed versions.
    Non-prose segments and content outside the body region are kept as-is.
    """
    # Build a map: line_index -> replacement text (for prose segments only)
    line_replacements = {}
    prose_line_groups = {}  # first_line -> (all_lines, replacement_text)

    for seg in segments:
        if seg["is_prose"] and "processed" in seg:
            first_line = seg["original_lines"][0]
            prose_line_groups[first_line] = (seg["original_lines"], seg["processed"])
            # Mark all lines in this group
            for li in seg["original_lines"]:
                line_replacements[li] = first_line  # point to group leader

    result = []
    skip_until = -1

    for i, line in enumerate(lines):
        if i < body_start or i >= body_end:
            # Outside body region -- keep as-is
            result.append(line)
            continue

        if i <= skip_until:
            continue

        if i in line_replacements:
            leader = line_replacements[i]
            if i == leader:
                # This is the first line of a prose group -- emit replacement
                all_lines, replacement = prose_line_groups[leader]
                result.append(replacement)
                skip_until = max(all_lines)
            # else: this line is part of a group but not the leader -- skip
            continue

        # Non-prose line in body -- keep as-is
        result.append(line)

    return "\n".join(result)


# ── Main ──────────────────────────────────────────────────────────

def main():
    if not API_KEY and not DRY_RUN:
        print("ERROR: Set API_KEY before running.")
        sys.exit(1)

    print(f"Reading {TEX_FILE}...")
    original = TEX_FILE.read_text(encoding="utf-8")
    lines = original.split("\n")
    print(f"  Total lines: {len(lines)}")

    # Parse
    body_start, body_end = find_body_region(lines)
    print(f"  Body region: lines {body_start + 1} to {body_end} "
          f"({body_end - body_start} lines)")

    segments = parse_body(lines, body_start, body_end)
    prose_segments = [s for s in segments if s["is_prose"]]
    non_prose_count = sum(1 for s in segments if not s["is_prose"])
    print(f"  Found {len(prose_segments)} prose segments to process")
    print(f"  Found {non_prose_count} non-prose segments (preserved verbatim)")

    # Process each prose segment
    processed_count = 0
    stopped_early = False
    total_chunks = 0
    total_placeholders = 0

    for seg_idx, seg in enumerate(prose_segments):
        text = seg["text"]
        # Replace placeholders
        protected, mapping = protect_latex(text)
        total_placeholders += len(mapping)
        # Chunk
        chunks = chunk_by_sentences(protected, MAX_CHUNK_CHARS)
        total_chunks += len(chunks)

        # Build personalTerms for this segment
        terms = PERSONAL_TERMS + list(mapping.keys())

        if DRY_RUN:
            max_chunk = max(len(c) for c in chunks) if chunks else 0
            min_chunk = min(len(c) for c in chunks) if chunks else 0
            print(f"  [DRY-RUN] Seg {seg_idx + 1} (line {seg['line_idx'] + 1}): "
                  f"{len(chunks)} chunks, {len(mapping)} placeholders, "
                  f"chunk range={min_chunk}-{max_chunk} chars")
            seg["processed"] = text  # keep original in dry-run
            continue

        # Call API for each chunk
        print(f"\nSegment {seg_idx + 1}/{len(prose_segments)} "
              f"(line {seg['line_idx'] + 1}, {len(chunks)} chunks):")
        result_chunks = []
        for i, chunk in enumerate(chunks):
            print(f"  Chunk {i + 1}/{len(chunks)} ({len(chunk)} chars)...", end=" ")
            result = call_humanizer_api(chunk, terms)
            if result is None:  # 402 stop
                stopped_early = True
                result_chunks.append(chunk)  # keep original
                print("STOPPED (402)")
                break
            result_chunks.append(result)
            print("OK")
            if i < len(chunks) - 1:
                time.sleep(REQUEST_DELAY)

        humanized = " ".join(result_chunks)
        # Restore placeholders
        restored = restore_placeholders(humanized, mapping)
        seg["processed"] = restored
        processed_count += 1

        if stopped_early:
            print(f"\nStopped after {processed_count} segments due to 402.")
            # Mark remaining segments with original text
            for remaining in prose_segments[seg_idx + 1:]:
                remaining["processed"] = remaining["text"]
            break

        # Delay between segments
        if seg_idx < len(prose_segments) - 1:
            time.sleep(REQUEST_DELAY)

    # Summary stats
    print(f"\n{'=' * 60}")
    print(f"Total prose segments: {len(prose_segments)}")
    print(f"Total chunks: {total_chunks}")
    print(f"Total placeholders: {total_placeholders}")

    # Rebuild and write
    if not DRY_RUN:
        print(f"\nProcessed {processed_count}/{len(prose_segments)} segments")
        rebuilt = rebuild_tex(lines, segments, body_start, body_end)

        # Verify no leftover placeholders (number-only [101], [201], etc.)
        leftover = re.findall(r"\[\d{3}\]", rebuilt)
        if leftover:
            print(f"WARNING: {len(leftover)} unrestored placeholders found!")
            for token in leftover[:10]:
                print(f"  - {token}")
        else:
            print("Placeholder check: all restored successfully")

        TEX_FILE.write_text(rebuilt, encoding="utf-8")
        print(f"Wrote processed text to {TEX_FILE}")

        # Count verification
        new_lines = rebuilt.split("\n")
        print(f"Original lines: {len(lines)}, New lines: {len(new_lines)}")
    else:
        print(f"\n[DRY-RUN] Would process {len(prose_segments)} segments. "
              f"No files modified.")

    print("\nDone.")


if __name__ == "__main__":
    main()
