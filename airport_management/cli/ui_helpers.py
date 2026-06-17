"""Shared UI formatting helpers for the CLI."""

from __future__ import annotations

import os
import sys

# ── Colour / ANSI codes ─────────────────────────────────────────────────────

BOLD = "\033[1m"
DIM = "\033[2m"
RESET = "\033[0m"
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
CYAN = "\033[96m"
WHITE = "\033[97m"
MAGENTA = "\033[95m"
BG_BLUE = "\033[44m"
BG_GREEN = "\033[42m"
BG_RED = "\033[41m"
BG_YELLOW = "\033[43m"

# Disable colours when not a TTY or when NO_COLOR is set
if not sys.stdout.isatty() or os.environ.get("NO_COLOR"):
    BOLD = DIM = RESET = ""
    RED = GREEN = YELLOW = BLUE = CYAN = WHITE = MAGENTA = ""
    BG_BLUE = BG_GREEN = BG_RED = BG_YELLOW = ""


# ── Box-drawing helpers ──────────────────────────────────────────────────────

BOX_H = "\u2500"  # ─
BOX_V = "\u2502"  # │
BOX_TL = "\u250c"  # ┌
BOX_TR = "\u2510"  # ┐
BOX_BL = "\u2514"  # └
BOX_BR = "\u2518"  # ┘
BOX_T = "\u252c"   # ┬
BOX_B = "\u2534"   # ┴
BOX_L = "\u251c"   # ├
BOX_R = "\u2524"   # ┤
BOX_X = "\u253c"   # ┼


def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def print_header(title: str) -> None:
    width = 60
    print()
    print(f"{BG_BLUE}{WHITE}{BOLD} {title:^{width}} {RESET}")
    print(f"{BLUE}{BOX_H * (width + 2)}{RESET}")
    print()


def print_subheader(title: str) -> None:
    print(f"\n  {CYAN}{BOLD}{title}{RESET}")
    print(f"  {DIM}{BOX_H * 50}{RESET}")


def print_success(message: str) -> None:
    print(f"  {GREEN}\u2714 {message}{RESET}")


def print_error(message: str) -> None:
    print(f"  {RED}\u2718 Error: {message}{RESET}")


def print_warning(message: str) -> None:
    print(f"  {YELLOW}\u26a0 {message}{RESET}")


def print_info(message: str) -> None:
    print(f"  {BLUE}\u2139 {message}{RESET}")


def print_field(label: str, value: str, indent: int = 4) -> None:
    padding = " " * indent
    print(f"{padding}{DIM}{label}:{RESET} {WHITE}{value}{RESET}")


def print_divider() -> None:
    print(f"  {DIM}{BOX_H * 50}{RESET}")


def print_menu(title: str, options: list[tuple[str, str]]) -> None:
    print_header(title)
    for key, label in options:
        print(f"    {CYAN}[{key}]{RESET}  {label}")
    print()


def prompt(label: str, default: str = "") -> str:
    suffix = f" [{default}]" if default else ""
    try:
        value = input(f"  {YELLOW}\u25b6 {label}{suffix}: {RESET}").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return default
    return value if value else default


def prompt_int(label: str, default: int | None = None) -> int | None:
    raw = prompt(label, str(default) if default is not None else "")
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError:
        print_error(f"'{raw}' is not a valid integer")
        return None


def prompt_float(label: str, default: float | None = None) -> float | None:
    raw = prompt(label, f"{default}" if default is not None else "")
    if not raw:
        return default
    try:
        return float(raw)
    except ValueError:
        print_error(f"'{raw}' is not a valid number")
        return None


def prompt_choice(label: str, choices: list[str]) -> str | None:
    formatted = "/".join(choices)
    raw = prompt(f"{label} ({formatted})")
    if raw in choices:
        return raw
    if raw:
        print_error(f"Invalid choice. Pick one of: {formatted}")
    return None


def confirm(message: str) -> bool:
    raw = prompt(f"{message} (y/n)", "n")
    return raw.lower() in ("y", "yes")


def pause() -> None:
    prompt("Press Enter to continue")


def print_table(headers: list[str], rows: list[list[str]]) -> None:
    if not rows:
        print_info("No data to display.")
        return

    col_widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            col_widths[i] = max(col_widths[i], len(cell))

    def format_row(cells: list[str], sep: str = BOX_V) -> str:
        parts = []
        for i, cell in enumerate(cells):
            parts.append(f" {cell:<{col_widths[i]}} ")
        return f"  {sep}" + f"{sep}".join(parts) + f"{sep}"

    def separator(left: str, mid: str, right: str) -> str:
        parts = [left]
        for i, w in enumerate(col_widths):
            parts.append(BOX_H * (w + 2))
            parts.append(mid if i < len(col_widths) - 1 else right)
        return "  " + "".join(parts)

    print(separator(BOX_TL, BOX_T, BOX_TR))
    print(f"{BOLD}{format_row(headers)}{RESET}")
    print(separator(BOX_L, BOX_X, BOX_R))
    for row in rows:
        print(format_row(row))
    print(separator(BOX_BL, BOX_B, BOX_BR))
