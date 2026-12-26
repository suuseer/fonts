#!/usr/bin/env python3
"""
I.Ming Charset Limit Script

Upstream I.Ming maps ~60k glyphs, including tens of thousands of rare CJK
Extension characters. Serving them all produces ~350 @font-face rules
(~84 KB gzip CSS that every page must download and parse) and leaves most
chunks unused by normal pages.

This script trims the font to the characters a Chinese blog actually needs:

  - every non-ideograph code point already in the font is kept untouched
    (Latin, digits, punctuation, full-width forms, symbols, kana, ...)
  - ideographs are kept only when they belong to
      * GB2312 hanzi (6,763 common simplified characters), or
      * Big5 Level 1 (5,401 common traditional characters)

The union is ~8.8k ideographs and covers the site's full text. Characters
outside the set fall back to the generic serif stack in CSS.

Because cn-font-split sorts characters by frequency, chunking the trimmed font
keeps the same leading chunks for common text — pages download the same
glyph chunks as before while CSS + chunk count drop sharply.
"""

import sys
from pathlib import Path

try:
    from fontTools.ttLib import TTFont
    from fontTools.subset import Options, Subsetter
except ImportError:
    print("fonttools is required for iming-charset-limit.py", file=sys.stderr)
    sys.exit(1)


# CJK ideograph blocks that may be trimmed. Everything outside these ranges
# (Latin, Greek, Cyrillic, punctuation, symbols, kana, Hangul, ...) is kept.
IDEOGRAPH_RANGES = (
    (0x3400, 0x4DBF),    # CJK Unified Ideographs Extension A
    (0x4E00, 0x9FFF),    # CJK Unified Ideographs
    (0xF900, 0xFAFF),    # CJK Compatibility Ideographs
    (0x20000, 0x2FA1F),  # Extensions B-F + Compatibility Supplement
    (0x30000, 0x323AF),  # Extensions G-H
)

GB2312_HANZI = None
BIG5_LEVEL1_HANZI = None


def _decode_hanzi(encoding, hi_range, lo_range, skip_7f=False):
    chars = set()
    for hi in hi_range:
        for lo in lo_range:
            if skip_7f and lo == 0x7F:
                continue
            try:
                ch = bytes([hi, lo]).decode(encoding)
            except UnicodeDecodeError:
                continue
            if len(ch) == 1:
                chars.add(ord(ch))
    return chars


def allowed_ideographs():
    """GB2312 hanzi + Big5 Level 1 hanzi (common simplified + traditional)."""
    global GB2312_HANZI, BIG5_LEVEL1_HANZI
    if GB2312_HANZI is None:
        GB2312_HANZI = _decode_hanzi('gb2312', range(0xB0, 0xF8), range(0xA1, 0xFF))
        # Big5 Level 1 occupies A440-C67E (5,401 characters).
        BIG5_LEVEL1_HANZI = _decode_hanzi(
            'big5', range(0xA4, 0xC7), range(0x40, 0xFF), skip_7f=True
        )
    return GB2312_HANZI | BIG5_LEVEL1_HANZI


def is_ideograph(cp: int) -> bool:
    for lo, hi in IDEOGRAPH_RANGES:
        if lo <= cp <= hi:
            return True
    return False


def limit_charset(font_path: Path) -> bool:
    print(f"Loading font: {font_path}")
    font = TTFont(font_path)
    cmap = font.getBestCmap() or {}
    before_cmap = len(cmap)
    before_glyphs = len(font.getGlyphOrder())

    keep_ideo = allowed_ideographs()
    unicodes = []
    dropped_ideo = 0
    for cp in cmap:
        if is_ideograph(cp) and cp not in keep_ideo:
            dropped_ideo += 1
            continue
        unicodes.append(cp)

    if dropped_ideo == 0:
        print("No ideographs to drop; font already limited")
        font.close()
        return True

    options = Options()
    # Keep all OpenType features: iming-halt-fix.py edits the GPOS 'halt'
    # feature, and the punctuation metrics rely on those lookups.
    options.layout_features = ['*']
    options.name_IDs = ['*']
    options.name_languages = ['*']
    options.notdef_outline = True
    options.recommended_glyphs = True
    options.glyph_names = False
    options.prune_unicode_ranges = True
    options.recalc_bounds = True

    subsetter = Subsetter(options=options)
    subsetter.populate(unicodes=unicodes)
    subsetter.subset(font)
    font.save(font_path)
    font.close()

    check = TTFont(font_path)
    after_cmap = len(check.getBestCmap() or {})
    after_glyphs = len(check.getGlyphOrder())
    check.close()

    print(
        f"Charset limited: cmap {before_cmap} -> {after_cmap} "
        f"(dropped {dropped_ideo} ideographs), "
        f"glyphs {before_glyphs} -> {after_glyphs}"
    )
    return True


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: iming-charset-limit.py <font_path>", file=sys.stderr)
        sys.exit(1)

    font_path = Path(sys.argv[1])
    try:
        limit_charset(font_path)
    except Exception as exc:  # noqa: BLE001
        print(f"Failed to limit charset for {font_path}: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
