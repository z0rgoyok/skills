#!/usr/bin/env python3
"""Калькулятор контраста WCAG 2.x для анти-слоп проверок UI.

Использование:
    python3 scripts/contrast_check.py "#2F2F2F" "#FFFFFF"
    python3 scripts/contrast_check.py 808080 FFFFFF
    python3 scripts/contrast_check.py --pairs "#2F2F2F:#FFFFFF" "#FFFFFF:#81BB3C"
    python3 scripts/contrast_check.py --selftest

Выводит коэффициент контраста и вердикт PASS/FAIL для:
- обычного текста (AA >= 4.5:1, AAA >= 7.0:1);
- крупного текста и границ UI-компонентов (AA >= 3.0:1).

Код возврата 0 — если все переданные пары прошли AA для обычного текста
(или --large для проверки порога 3.0:1).
"""

from __future__ import annotations

import argparse
import re
import sys

NAMED_COLORS: dict[str, tuple[int, int, int]] = {
    "black": (0, 0, 0),
    "white": (255, 255, 255),
}

SELFTEST_CASES: list[tuple[str, str, float, bool, bool]] = [
    ("#000000", "#FFFFFF", 21.00, True, True),
    ("#FFFFFF", "#333333", 12.63, True, True),
    ("#FFFFFF", "#666666", 5.74, True, True),
    ("#777777", "#FFFFFF", 4.48, False, True),
    ("#777777", "#070707", 4.50, False, True),  # 4.4983 -> FAIL < 4.5
    ("#FFFFFF", "#888888", 3.54, False, True),
    ("#555555", "#000000", 2.82, False, False),
]


def parse_color(value: str) -> tuple[int, int, int]:
    cleaned = value.strip().lower()
    if cleaned in NAMED_COLORS:
        return NAMED_COLORS[cleaned]
    hex_part = cleaned.lstrip("#")
    if len(hex_part) == 3 and re.fullmatch(r"[0-9a-f]{3}", hex_part):
        hex_part = "".join(ch * 2 for ch in hex_part)
    if not re.fullmatch(r"[0-9a-f]{6}", hex_part):
        raise ValueError(f"Ожидался HEX-цвет вида #RRGGBB или #RGB, получено: {value!r}")
    return tuple(int(hex_part[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def linearize(channel: int) -> float:
    c = channel / 255.0
    if c <= 0.03928:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    r, g, b = (linearize(ch) for ch in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(fg: str, bg: str) -> float:
    l1, l2 = sorted(
        (relative_luminance(parse_color(fg)), relative_luminance(parse_color(bg))),
        reverse=True,
    )
    return (l1 + 0.05) / (l2 + 0.05)


def format_verdict(fg: str, bg: str, require_large_only: bool = False) -> tuple[str, bool]:
    ratio = contrast_ratio(fg, bg)
    # Сравниваем неокруглённый коэффициент, чтобы 4.498:1 не проходило как 4.50.
    pass_normal = ratio >= 4.5
    pass_large = ratio >= 3.0
    pass_aaa = ratio >= 7.0
    normal_status = "PASS" if pass_normal else "FAIL"
    large_status = "PASS" if pass_large else "FAIL"
    aaa_note = " (AAA)" if pass_aaa else ""
    line = (
        f"{fg} on {bg} -> {ratio:.2f}:1 | "
        f"normal(4.5): {normal_status}{aaa_note} | "
        f"large/UI(3.0): {large_status}"
    )
    ok = pass_large if require_large_only else pass_normal
    return line, ok


def run_selftest() -> int:
    failed = 0
    for fg, bg, expected_round, exp_normal, exp_large in SELFTEST_CASES:
        ratio = contrast_ratio(fg, bg)
        got_normal = ratio >= 4.5
        got_large = ratio >= 3.0
        if (
            abs(round(ratio, 2) - expected_round) > 0.01
            or got_normal != exp_normal
            or got_large != exp_large
        ):
            print(
                f"SELFTEST FAIL: {fg} on {bg}: got {ratio:.4f} "
                f"(normal={got_normal}, large={got_large})",
                file=sys.stderr,
            )
            failed += 1
    if failed:
        return 1
    print(f"SELFTEST OK ({len(SELFTEST_CASES)} pairs verified)")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("colors", nargs="*", help="Два цвета: <foreground> <background>")
    parser.add_argument(
        "--pairs",
        nargs="+",
        help="Список пар вида #FG:#BG для пакетной проверки",
    )
    parser.add_argument(
        "--large",
        action="store_true",
        help="Считать успехом прохождение порога 3.0:1 (крупный текст и границы UI)",
    )
    parser.add_argument(
        "--selftest",
        action="store_true",
        help="Проверить точность формулы на эталонных парах",
    )
    args = parser.parse_args(argv)

    if args.selftest:
        return run_selftest()

    pairs: list[tuple[str, str]] = []
    if args.pairs:
        for item in args.pairs:
            if ":" not in item:
                print(f"Ожидался формат FG:BG, получено: {item!r}", file=sys.stderr)
                return 2
            fg, bg = item.split(":", 1)
            pairs.append((fg, bg))
    elif len(args.colors) == 2:
        pairs.append((args.colors[0], args.colors[1]))
    else:
        parser.print_help(sys.stderr)
        return 2

    all_ok = True
    try:
        for fg, bg in pairs:
            line, ok = format_verdict(fg, bg, require_large_only=args.large)
            print(line)
            all_ok = all_ok and ok
    except ValueError as error:
        print(f"contrast_check: {error}", file=sys.stderr)
        return 2
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
