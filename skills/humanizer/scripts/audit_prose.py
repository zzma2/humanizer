#!/usr/bin/env python3
"""Zero-dependency prose auditor for Humanizer v5.1+.

Detects mechanical AI writing tells, arXiv:2610.29162 psycholinguistic compression
friction, academic/LaTeX micro-syntax traps, and Chinese AI phrases.

Usage:
  python scripts/audit_prose.py [--mode general|academic|latex|zh] [--max-words N] FILE [FILE ...]
  cat draft.txt | python scripts/audit_prose.py --mode academic -
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

GENERAL_AI_WORDS = [
    r"\badditionally\b",
    r"\bbolster(?:s|ed|ing)?\b",
    r"\bbreathtaking\b",
    r"\bcrucial\b",
    r"\bdeep\s+dive\b",
    r"\bdelve(?:s|d|ing)?\b",
    r"\benduring\b",
    r"\bgarner(?:s|ed|ing)?\b",
    r"\bgroundbreaking\b",
    r"\bhighlights?\b",
    r"\bhighlighting\b",
    r"\binterplay\b",
    r"\bintricate\b",
    r"\bintricacies\b",
    r"\blandscape\b",
    r"\bmeticulous(?:ly)?\b",
    r"\bnestled\b",
    r"\bnuanced\b",
    r"\bpivotal\b",
    r"\bquietly\b",
    r"\bshowcase(?:s|d|ing)?\b",
    r"\btapestry\b",
    r"\btestament\b",
    r"\bunderscore(?:s|d|ing)?\b",
    r"\bvibrant\b",
]

ACADEMIC_EXTRA_WORDS = [
    r"\bmoreover\b",
    r"\bfurthermore\b",
    r"\bnevertheless\b",
    r"\bnotably\b",
    r"\bimportantly\b",
    r"\bultimately\b",
    r"\bfundamentally\b",
    r"\bessentially\b",
    r"\bparadigm(?:s)?\b",
    r"\bholistic\b",
    r"\bleverag(?:e|es|ed|ing)\b",
    r"\bseamless(?:ly)?\b",
    r"\bcompelling\b",
    r"\bmultifaceted\b",
    r"\bvaluable\b",
    r"\bkey\s+(?:role|factor|finding|challenge|gap|aspect|symptom|history|insight|takeaway)\b",
    r"\brobust(?:ly|ness)?\b",
    r"\benhanc(?:e|es|ed|ing)\b",
]

STRUCTURAL_TELLS = [
    ("not-X-but-Y (§1)", r"\bnot\s+(?:just|only|merely)\b"),
    ("rather-than (§1)", r"\brather\s+than\b"),
    ("deep-saying (§3)", r"\b(?:at its core|what really matters|the deeper issue|the currency of|the architecture of)\b"),
    ("staged-opener (§4)", r"\b(?:let's dive in|here's the thing|the hard part is|the part worth|i'm thrilled to announce|without further ado)\b"),
    ("arguing-no-one (§5)", r"\b(?:i'm not saying|don't get me wrong|some might say|a tempting approach would be)\b"),
    ("stacked-qualifier (§9)", r"\b(?:could potentially|might arguably|could possibly|may potentially)\b"),
    ("shallow-ing (§15)", r",\s*(?:highlighting|underscoring|emphasizing|ensuring|reflecting|symbolizing|showcasing|fostering|cultivating)\b"),
    ("copulative-avoidance (§18)", r"\b(?:serves?|stands?|functions?|operates?)\s+as\b|\bboasts?\b"),
    ("chatbot-residue (§22)", r"\b(?:great question!|you're absolutely right|i hope this helps|let me know if you'd like)\b"),
    ("layout-leakage (§33)", r"\b(?:bottom strip|context strip|the table below compares)\b"),
]

ZH_TELLS = [
    ("不仅…更… / 不是…而是… (§1)", r"不仅(?:仅)?[^。！？\n]{1,20}(?:更|而且)|不是[^。！？\n]{1,15}而是"),
    ("高频套词/包装词 (§12/§33)", r"凸显了|彰显了|赋能|抓手|闭环|底层逻辑|全链路|深度剖析|多维度|范式转变|不可或缺|里程碑式"),
    ("机械过渡/收尾词 (§2/§33)", r"(?:值得注意的是|值得一提的是|显而易见的是|综上所述|总而言之|归根结底|本质上|奠定了坚实基础|具有深远(?:的)?(?:理论|实践)?意义)"),
    ("报幕/元叙事 (§4/§25)", r"下面我们将从以下几个方面|具体来说，?(?:包含|包括)以下几点|让我们深入探讨"),
]

STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "of", "in", "on", "at", "to", "for", "with", "by", "from",
    "as", "into", "over", "under", "across", "through", "between", "among", "against", "without",
    "within", "during", "before", "after", "about", "above", "below", "than", "that", "which", "who",
    "whom", "whose", "where", "when", "while", "whereas", "although", "though", "because", "since",
    "if", "unless", "until", "whether", "is", "are", "was", "were", "be", "been", "being", "has",
    "have", "had", "do", "does", "did", "can", "could", "will", "would", "shall", "should", "may",
    "might", "must", "not", "no", "nor", "so", "yet", "both", "either", "neither", "each", "every",
    "all", "any", "some", "most", "more", "less", "few", "many", "such", "this", "these", "that",
    "those", "it", "its", "they", "their", "them", "we", "our", "us", "you", "your", "he", "she",
    "his", "her", "also", "still", "only", "just", "very", "often", "even", "here", "there", "then",
}

COMMON_VERBS = {
    "show", "shows", "showed", "shown", "use", "uses", "used", "using", "make", "makes", "made",
    "keep", "keeps", "kept", "give", "gives", "gave", "given", "take", "takes", "took", "taken",
    "find", "finds", "found", "test", "tests", "tested", "train", "trains", "trained", "build",
    "builds", "built", "check", "checks", "checked", "compare", "compares", "compared", "report",
    "reports", "reported", "improve", "improves", "improved", "reduce", "reduces", "reduced",
    "increase", "increases", "increased", "remain", "remains", "remained", "require", "requires",
    "required", "depend", "depends", "depended", "allow", "allows", "allowed", "include", "includes",
    "included", "provide", "provides", "provided", "fail", "fails", "failed", "drop", "drops",
    "dropped", "raise", "raises", "raised", "lower", "lowers", "lowered", "help", "helps", "helped",
    "lead", "leads", "led", "leave", "leaves", "left", "pair", "pairs", "paired", "track", "tracks",
    "tracked", "score", "scores", "scored", "separate", "separates", "separated", "evaluate",
    "evaluates", "evaluated", "organize", "organizes", "organized", "map", "maps", "mapped",
}

INANIMATE_VERBS = re.compile(
    r"\b(?:curation|formatting|boxes|metrics|scores|tables|prompts|weights|tokens|benchmarks|audits|"
    r"pipelines|workflows|rubrics|records|notes)\s+(?:decide|decides|choose|chooses|know|knows|"
    r"understand|understands|believe|believes|want|wants|think|thinks)\b",
    re.I,
)


def strip_latex_for_prose(text: str) -> str:
    """Remove preamble, comments, commands, math, and citations while keeping prose."""
    m_doc = re.search(r"\\begin\{document\}", text)
    if m_doc:
        text = text[m_doc.end():]
    m_end = re.search(r"\\end\{document\}", text)
    if m_end:
        text = text[:m_end.start()]
    out = re.sub(r"(?<!\\)%.*", "", text)
    # Remove non-prose metadata & formatting declarations
    out = re.sub(r"\\(?:title|author|thanks|markboth|journalname|hyphenation|fontsize|selectfont|rowcolor|definecolor)\b(?:\[[^\]]*\])?(?:\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\})*", " ", out)
    out = re.sub(r"\\begin\{(?:tabularx?|longtable)\}(?:\[[^\]]*\])?(?:\{[^}]*\}){1,2}", "\n\n", out)
    out = re.sub(r"\\end\{(?:tabularx?|longtable|table\*?|figure\*?|center|itemize|enumerate|minipage)\}", "\n\n", out)
    out = re.sub(r"\\begin\{(?:table\*?|figure\*?|center|itemize|enumerate|minipage|abstract|IEEEkeywords)\}(?:\[[^\]]*\])?(?:\{[^}]*\})?", "\n\n", out)
    out = re.sub(r"\\multicolumn\{[^}]*\}\{[^}]*\}\{([^}]*)\}", r"\n\n\1\n\n", out)
    out = re.sub(r"\\begin\{(?:equation|align)\*?\}.*?\\end\{(?:equation|align)\*?\}", " [EQ] ", out, flags=re.S)
    out = re.sub(r"\$\$.*?\$\$", " [EQ] ", out, flags=re.S)
    out = re.sub(r"\$[^$\n]+\$", " [MATH] ", out)
    out = re.sub(r"\\(?:earlyfloat)?cite\w*(?:\[[^\]]*\])*\{[^}]*\}", "", out)
    out = re.sub(r"\\(?:label|ref|eqref|input|include|includegraphics|bibliography|bibliographystyle|bstctlcite|nocite|usepackage|documentclass|setlength|addtolength|renewcommand|newcommand|patchcmd|setcounter|addlinespace|vspace|hspace|kern|fboxsep)(?:\[[^\]]*\])*(?:\{[^}]*\})*", "", out)
    out = re.sub(r"\\(?:emph|textbf|textit|textrm|textsf|texttt|mbox|underline|textcolor\{[^}]*\})\{([^}]*)\}", r"\1", out)
    out = re.sub(r"\\(?:section|subsection|subsubsection|paragraph)\*?\{([^}]*)\}", r"\n\n\1.\n\n", out)
    out = re.sub(r"\\(?:item|newline|par|toprule|midrule|bottomrule|endfirsthead|endhead|endfoot|endlastfoot)\b", "\n\n", out)
    out = out.replace("\\\\", "\n\n").replace("&", "\n\n")
    out = re.sub(r"\\[a-zA-Z@]+\*?(?:\[[^\]]*\])?", " ", out)
    out = out.replace("~", " ").replace("{", "").replace("}", "")
    return out


def strip_direct_quotes(text: str) -> str:
    """Mask quoted strings so direct quotes are never flagged."""
    text = re.sub(r'"[^"\n]{2,300}"', '"[QUOTE]"', text)
    text = re.sub(r"``[^'\n]{2,300}''", "``[QUOTE]''", text)
    text = re.sub(r"“[^”\n]{2,300}”", "“[QUOTE]”", text)
    return text


def split_sentences(text: str) -> list[str]:
    clean = re.sub(r"\b(?:Fig|Figs|Tab|Eq|Sec|Section|Sections|et\s+al|Dr|Mr|Ms|Prof|vs|e\.g|i\.e|U\.S)\.", lambda m: m.group(0).replace(".", "<DOT>"), text)
    parts = re.split(r"(?<=[.!?])\s+|\n{2,}", clean)
    return [p.replace("<DOT>", ".").strip() for p in parts if len(p.strip()) > 3]


def find_stacked_nouns(sentence: str) -> list[str]:
    """Heuristic for 4+ consecutive unbroken pre-nominal/noun tokens inside a single clause."""
    hits: list[str] = []
    # Respect punctuation boundaries so commas/colons/parens never merge adjacent phrases
    for chunk in re.split(r"[,;:()\[\]/—–]|(?:\s--\s)", sentence):
        tokens = re.findall(r"[A-Za-z][A-Za-z0-9\-]*", chunk)
        run: list[str] = []
        for tok in tokens:
            low = tok.lower()
            is_verbish = (
                low in COMMON_VERBS
                or (len(low) > 5 and (low.endswith("ed") or low.endswith("ing") or low.endswith("ize") or low.endswith("izes") or low.endswith("ate") or low.endswith("ates")))
                or low in ("how", "why", "what", "which", "whose", "where", "when", "however", "therefore", "instead", "thus", "despite", "across", "among", "toward", "towards", "beyond", "rather", "whether", "unlike", "via", "per")
            )
            is_break = (
                low in STOPWORDS
                or is_verbish
                or low.endswith("ly")
                or tok.isupper()
                or (tok[0].isupper() and len(run) > 0)
            )
            if is_break:
                if len(run) >= 4:
                    hits.append(" ".join(run))
                run = []
            else:
                run.append(tok)
        if len(run) >= 4:
            hits.append(" ".join(run))
    return hits


def audit_abbreviations(raw_text: str) -> list[str]:
    """Check standalone ALLCAPS abbreviations (3-6 letters) defined before or at first use."""
    ignore = {"PDF", "URL", "API", "SQL", "GPU", "CPU", "MRI", "HTML", "JSON", "YAML", "HTTP", "HTTPS", "IEEE", "ACL", "NLP", "USA", "SAR", "HIPAA", "GDPR", "FDA", "ASCII", "UTF", "SVG", "PNG", "DOI", "ISBN", "ISSN"}
    clean = re.sub(r"(?<!\\)%.*", "", raw_text)
    clean = re.sub(r"\\caption(?:\[[^\]]*\])?\{[^}]*\}", "", clean)
    clean = re.sub(r"\\(?:cite|earlyfloatcite|label|ref|eqref|includegraphics|input)\w*(?:\[[^\]]*\])*\{[^}]*\}", "", clean)
    warnings: list[str] = []
    seen = set()
    for m in re.finditer(r"(?<![A-Za-z0-9\-\\])([A-Z]{3,6})s?(?![A-Za-z0-9\-])", clean):
        abbr = m.group(1)
        if abbr in ignore or abbr in seen:
            continue
        seen.add(abbr)
        m_def = re.search(rf"\({re.escape(abbr)}s?(?:\\cite\{{[^}}]*\}})?\)", clean)
        if m_def is None:
            warnings.append(f"{abbr}: used without '(... ({abbr}))' definition")
        elif m.start() < m_def.start() - 1:
            warnings.append(f"{abbr}: first standalone use precedes definition")
    return warnings


def audit_file(label: str, raw_text: str, mode: str, max_words: int | None) -> int:
    is_latex = mode == "latex" or label.endswith(".tex")
    is_academic = mode in ("academic", "latex") or is_latex
    has_zh = mode == "zh" or bool(re.search(r"[\u4e00-\u9fff]", raw_text))

    scan_raw = raw_text
    line_offset = 0
    if is_latex:
        m_doc = re.search(r"\\begin\{document\}", raw_text)
        if m_doc:
            line_offset = raw_text[:m_doc.end()].count("\n")
            scan_raw = raw_text[m_doc.end():]
    prose = strip_latex_for_prose(raw_text) if is_latex else raw_text
    prose_no_quotes = strip_direct_quotes(prose)

    issues = 0
    print(f"\n=== AUDIT: {label} (mode={mode}) ===")

    # Word counts (plus CJK char count and abstract count if LaTeX)
    ws_words = len(prose.split())
    hyph_words = len(re.findall(r"[A-Za-z0-9]+", prose))
    cjk_chars = len(re.findall(r"[\u4e00-\u9fff]", prose))
    if has_zh:
        print(f"Length: cjk_chars={cjk_chars}, en_words_ws={ws_words}, en_words_hyphen={hyph_words}")
    else:
        print(f"Words: whitespace={ws_words}, hyphen-split={hyph_words}")
    if max_words is not None and (ws_words > max_words or hyph_words > max_words):
        print(f"  [LIMIT] Exceeds --max-words {max_words} (ws={ws_words}, hyph={hyph_words})")
        issues += 1
    if is_latex:
        m_abs = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", raw_text, re.S)
        if m_abs:
            ab = " ".join(m_abs.group(1).split())
            print(f"  Abstract words: whitespace={len(ab.split())}, hyphen-split={len(re.findall(r'[A-Za-z0-9]+', ab))}")

    # 1. Word-level AI buzzwords & academic connector clusters
    word_patterns = list(GENERAL_AI_WORDS) + (ACADEMIC_EXTRA_WORDS if is_academic else [])
    word_re = re.compile("|".join(word_patterns), re.I)
    buzz_hits = []
    for ln_no, line in enumerate(scan_raw.splitlines(), 1 + line_offset):
        if is_latex and line.strip().startswith("%"):
            continue
        scan = strip_direct_quotes(strip_latex_for_prose(line) if is_latex else line)
        found = [m.group(0) for m in word_re.finditer(scan)]
        if found:
            buzz_hits.append((ln_no, found, scan.strip()[:100]))
    if buzz_hits:
        print(f"  [WORDS §12/§33] {len(buzz_hits)} line(s):")
        for ln_no, found, snip in buzz_hits[:20]:
            print(f"    L{ln_no}: {found}  | {snip}")
        issues += len(buzz_hits)

    # 2. Structural tells
    for tag, pat in STRUCTURAL_TELLS:
        rx = re.compile(pat, re.I)
        matches = []
        for ln_no, line in enumerate(scan_raw.splitlines(), 1 + line_offset):
            if is_latex and line.strip().startswith("%"):
                continue
            scan = strip_direct_quotes(strip_latex_for_prose(line) if is_latex else line)
            if rx.search(scan):
                matches.append((ln_no, scan.strip()[:100]))
        if matches:
            print(f"  [PATTERN {tag}] {len(matches)} line(s):")
            for ln_no, snip in matches[:10]:
                print(f"    L{ln_no}: {snip}")
            issues += len(matches)

    # 3. Dash overuse (§8, ignoring numeric ranges & LaTeX table rules)
    dash_lines = []
    for ln_no, line in enumerate(scan_raw.splitlines(), 1 + line_offset):
        if is_latex and line.strip().startswith("%"):
            continue
        scan = strip_direct_quotes(line)
        # Flag spaced dashes or em-dashes used as clause connectors (exclude numeric ranges)
        if re.search(r"(?:—|\s--\s|\s–\s|(?<!\d)---(?!\d))", scan):
            dash_lines.append((ln_no, scan.strip()[:100]))
    if len(dash_lines) >= 2:
        print(f"  [DASHES §8] {len(dash_lines)} line(s) with clause dashes:")
        for ln_no, snip in dash_lines[:10]:
            print(f"    L{ln_no}: {snip}")
        issues += len(dash_lines)

    # 4. Psycholinguistic friction (§27-§29)
    sentences = split_sentences(prose_no_quotes)
    long_sents = [(len(s.split()), s[:110]) for s in sentences if len(s.split()) > 34]
    if long_sents:
        print(f"  [LONG DEPENDENCY §28] {len(long_sents)} sentence(s) > 34 words:")
        for n, snip in long_sents[:10]:
            print(f"    ({n}w) {snip}...")
        issues += len(long_sents)

    noun_stacks = []
    for s in sentences:
        for hit in find_stacked_nouns(s):
            noun_stacks.append((hit, s[:95]))
    if noun_stacks:
        print(f"  [STACKED NOUNS §27] {len(noun_stacks)} candidate(s) (review manually):")
        for hit, snip in noun_stacks[:12]:
            print(f"    '{hit}'  | {snip}...")

    inanim = [m.group(0) for m in INANIMATE_VERBS.finditer(prose_no_quotes)]
    if inanim:
        print(f"  [INANIMATE VERB §29] {inanim}")
        issues += len(inanim)

    # 5. Repeated sentence openings (§7) & staccato runs (§34, per prose paragraph only)
    paragraphs = [p.strip() for p in re.split(r"\n{2,}", prose_no_quotes) if p.strip()]
    for para in paragraphs:
        p_sents = split_sentences(para)
        if len(p_sents) < 3:
            continue
        p_openers = [re.match(r"([A-Za-z]+)", s).group(1).lower() for s in p_sents if re.match(r"([A-Za-z]+)", s)]
        for i in range(len(p_openers) - 2):
            if p_openers[i] == p_openers[i + 1] == p_openers[i + 2] and p_openers[i] not in ("fig", "table", "section"):
                print(f"  [REPEATED OPENER §7] 3 consecutive sentences start with '{p_openers[i]}'")
                issues += 1
                break
        short_run = 0
        for s in p_sents:
            wc = len(s.split())
            if 4 <= wc <= 14:
                short_run += 1
                if short_run == 5:
                    print(f"  [STACCATO RUN §34] 5+ consecutive short sentences in one paragraph: '{s[:80]}'")
                    issues += 1
            else:
                short_run = 0

    # 6. Dangling "The" in table cells (§32)
    dangling_the = []
    for ln_no, line in enumerate(scan_raw.splitlines(), 1 + line_offset):
        if ("&" in line or "|" in line) and not line.strip().startswith("%"):
            if re.search(r"(?:^|[&|])\s*The\s+[a-z]", line):
                dangling_the.append((ln_no, line.strip()[:100]))
    if dangling_the:
        print(f"  [DANGLING TABLE 'The' §32] {len(dangling_the)} line(s):")
        for ln_no, snip in dangling_the[:10]:
            print(f"    L{ln_no}: {snip}")
        issues += len(dangling_the)

    # 7. Abbreviation first-use check (academic/LaTeX)
    if is_academic:
        abbr_warn = audit_abbreviations(scan_raw)
        if abbr_warn:
            print(f"  [ABBREVIATIONS §35] {len(abbr_warn)} notice(s):")
            for w in abbr_warn[:12]:
                print(f"    {w}")

    # 8. Chinese AI tells
    if has_zh:
        for tag, pat in ZH_TELLS:
            rx = re.compile(pat)
            zh_hits = []
            for ln_no, line in enumerate(raw_text.splitlines(), 1):
                found = rx.findall(line)
                if found:
                    zh_hits.append((ln_no, found, line.strip()[:80]))
            if zh_hits:
                print(f"  [ZH {tag}] {len(zh_hits)} line(s):")
                for ln_no, found, snip in zh_hits[:10]:
                    print(f"    L{ln_no}: {found} | {snip}")
                issues += len(zh_hits)

    if issues == 0:
        print("  PASS: 0 automated tells flagged.")
    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit prose for AI tells and processing friction.")
    parser.add_argument("--mode", choices=["general", "academic", "latex", "zh"], default="general")
    parser.add_argument("--max-words", type=int, default=None, help="Optional hard word-count ceiling")
    parser.add_argument("files", nargs="+", help="File paths or '-' for stdin")
    args = parser.parse_args()

    total_issues = 0
    for target in args.files:
        if target == "-":
            text = sys.stdin.read()
            total_issues += audit_file("<stdin>", text, args.mode, args.max_words)
        else:
            p = Path(target)
            if not p.is_file():
                print(f"ERROR: file not found: {target}", file=sys.stderr)
                return 2
            text = p.read_text(encoding="utf-8-sig", errors="replace")
            total_issues += audit_file(str(p), text, args.mode, args.max_words)
    return 1 if total_issues > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
