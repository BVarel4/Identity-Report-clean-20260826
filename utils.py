"""Helpers compartidos para IO, enlaces Falcon y salida en consola."""

import atexit
import csv
import json
import os
import shutil
import stat
import sys
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse


ANSI_CODES = {
    "reset": "\033[0m",
    "bold": "\033[1m",
    "blue": "\033[34m",
    "bright_blue": "\033[94m",
    "cyan": "\033[36m",
    "bright_cyan": "\033[96m",
    "green": "\033[32m",
    "bright_green": "\033[92m",
    "red": "\033[31m",
    "bright_red": "\033[91m",
    "yellow": "\033[33m",
    "bright_yellow": "\033[93m",
    "gray": "\033[90m",
    "magenta": "\033[35m",
    "bright_magenta": "\033[95m",
    "white": "\033[97m",
}

# Temas de consola. Los colores se declaran por rol, no por nombre de color, para
# que cambiar la identidad visual sea cambiar un tema y no perseguir cada llamada.
# Cada rol declara su RGB de referencia y su equivalente en la paleta ANSI clasica
# de 16 colores. El tono real que se emite depende de la profundidad detectada.
#
# Roles:
#   accent      estructura principal, medidores, fases activas
#   accent_alt  acento secundario y cierre de los degradados
#   brand       marca, insignia de fase y alarma visual
#   frame       marcos, rieles y separadores
#   muted       etiquetas y texto de apoyo
#   emphasis    valores destacados
#   ok/warn/fail semaforo de estado
#   data        contadores y metricas
THEMES = {
    # Verde acido de fosforo con alarmas en rojo sangre. Alto contraste, lectura
    # de intrusion en curso.
    "breach": {
        "roles": {
            "accent": ((0, 255, 65), "92"),
            "accent_alt": ((180, 255, 0), "93"),
            "brand": ((255, 0, 51), "91"),
            "frame": ((27, 77, 34), "32"),
            "muted": ((90, 110, 92), "90"),
            "emphasis": ((232, 245, 233), "97"),
            "ok": ((0, 255, 65), "92"),
            "warn": ((255, 179, 0), "93"),
            "fail": ((255, 0, 51), "91"),
            "data": ((0, 255, 200), "96"),
        },
        "gradient": ("accent", "accent_alt"),
        "gradient_brand": ("accent", "brand"),
    },
    # Fosforo verde monocromatico, sin rojos. Terminal antigua.
    "matrix": {
        "roles": {
            "accent": ((0, 255, 70), "92"),
            "accent_alt": ((0, 160, 44), "32"),
            "brand": ((198, 255, 205), "97"),
            "frame": ((20, 61, 26), "32"),
            "muted": ((74, 122, 80), "90"),
            "emphasis": ((214, 255, 219), "97"),
            "ok": ((0, 255, 70), "92"),
            "warn": ((214, 255, 100), "93"),
            "fail": ((255, 120, 120), "91"),
            "data": ((120, 255, 150), "92"),
        },
        "gradient": ("accent", "accent_alt"),
        "gradient_brand": ("accent", "emphasis"),
    },
    # Paleta neon cian y magenta original del proyecto.
    "synthwave": {
        "roles": {
            "accent": ((0, 240, 255), "96"),
            "accent_alt": ((168, 85, 247), "95"),
            "brand": ((255, 46, 151), "95"),
            "frame": ((75, 85, 99), "90"),
            "muted": ((107, 114, 128), "90"),
            "emphasis": ((229, 231, 235), "97"),
            "ok": ((57, 255, 20), "92"),
            "warn": ((255, 179, 0), "93"),
            "fail": ((255, 59, 59), "91"),
            "data": ((77, 159, 255), "94"),
        },
        "gradient": ("accent", "brand"),
        "gradient_brand": ("accent", "brand"),
    },
}

DEFAULT_THEME = "breach"

# Nombres de color heredados de la paleta anterior. Se conservan como alias para
# que cualquier llamada que no se haya migrado a roles siga resolviendo bien.
ROLE_ALIASES = {
    "bright_cyan": "accent",
    "cyan": "accent",
    "violet": "accent_alt",
    "bright_magenta": "brand",
    "magenta": "brand",
    "steel": "frame",
    "gray": "muted",
    "white": "emphasis",
    "bright_green": "ok",
    "green": "ok",
    "bright_yellow": "warn",
    "yellow": "warn",
    "bright_red": "fail",
    "red": "fail",
    "bright_blue": "data",
    "blue": "data",
}

# Juegos de glifos. El set unicode usa exclusivamente Box Drawing (U+2500-257F)
# y Block Elements (U+2580-259F), que son de ancho fijo de una celda en cualquier
# terminal monoespaciada. Se evitan dingbats como U+2714 porque tienen variante
# emoji y romperian la alineacion de columnas.
GLYPH_SETS = {
    "unicode": {
        "frame_tl": "┏",
        "frame_tr": "┓",
        "frame_bl": "┗",
        "frame_br": "┛",
        "frame_h": "━",
        "frame_v": "┃",
        "rail": "┃",
        "rail_open": "┣",
        "rail_close": "┗",
        "rail_h": "━",
        "section_mark": "◆",
        "flow": "▶",
        "bullet": "▪",
        "chip_l": "▐",
        "chip_r": "▌",
        "field": "▏",
        "meter_l": "▐",
        "meter_r": "▌",
        "meter_full": "█",
        "meter_empty": "░",
        # Se omite U+258C a proposito: es el mismo glifo que meter_r y el bloque
        # parcial quedaria pegado al cierre del medidor, dificil de distinguir.
        "meter_partials": " ▏▎▍▋▊▉",
        "ramp": "░▒▓█",
        "ramp_rev": "█▓▒░",
        "trace_l": "⟨",
        "trace_r": "⟩",
        "sep": "·",
        "tone_info": "▸",
        "tone_success": "◆",
        "tone_warning": "▲",
        "tone_error": "▮",
        "lbl_page": "p",
        "lbl_delta": "Δ",
        "lbl_sigma": "Σ",
    },
    "ascii": {
        "frame_tl": "+",
        "frame_tr": "+",
        "frame_bl": "+",
        "frame_br": "+",
        "frame_h": "-",
        "frame_v": "|",
        "rail": "|",
        "rail_open": "+",
        "rail_close": "+",
        "rail_h": "-",
        "section_mark": "*",
        "flow": ">",
        "bullet": "-",
        "chip_l": "[",
        "chip_r": "]",
        "field": "|",
        "meter_l": "[",
        "meter_r": "]",
        "meter_full": "#",
        "meter_empty": ".",
        "meter_partials": " ",
        "ramp": "..::",
        "ramp_rev": "::..",
        "trace_l": "[",
        "trace_r": "]",
        "sep": "//",
        "tone_info": ">>",
        "tone_success": "++",
        "tone_warning": "!!",
        "tone_error": "XX",
        "lbl_page": "page=",
        "lbl_delta": "signal=",
        "lbl_sigma": "total=",
    },
}

TONE_LABELS = {
    "info": "SIGNAL",
    "success": "OK",
    "warning": "WARN",
    "error": "FAIL",
}

TONE_COLORS = {
    "info": "accent",
    "success": "ok",
    "warning": "warn",
    "error": "fail",
}

SECTION_THEMES = {
    "pipeline": ("PHASE 0/5", "PRE-FLIGHT", "accent"),
    "fase discovery": ("PHASE 1/5", "DISCOVERY MATRIX", "accent"),
    "fase detail": ("PHASE 2/5", "DETAIL EXTRACTION", "accent_alt"),
    "render final": ("PHASE 3/5", "REPORT SYNTHESIS", "brand"),
    "auditoria del parseo": ("PHASE 4/5", "AUDIT TRACE", "warn"),
    "top riesgos": ("PANEL", "TOP RISK SIGNALS", "accent"),
    "archivos generados": ("PANEL", "ARTIFACT MANIFEST", "ok"),
    "advertencias": ("PANEL", "WARNING BUS", "warn"),
    "resumen final": ("PHASE 5/5", "INTEGRITY CHECK", "brand"),
}

SESSION_BOOT_TIME = datetime.now()
STATUS_LABEL_WIDTH = 24
PROGRESS_LABEL_WIDTH = 14
PROGRESS_METER_WIDTH = 22
GRADIENT_START = "accent"
GRADIENT_END = "accent_alt"
MISSION_BANNER = [
    "       ___ ____  _____ _   _ _____ ___ _______   __   ____  ___ ____  _  __",
    "      |_ _|  _ \\| ____| \\ | |_   _|_ _|_   _\\ \\ / /  |  _ \\|_ _/ ___|| |/ /",
    "       | || | | |  _| |  \\| | | |  | |  | |  \\ V /   | |_) || |\\___ \\| ' / ",
    "       | || |_| | |___| |\\  | | |  | |  | |   | |    |  _ < | | ___) | . \\ ",
    "      |___|____/|_____|_| \\_| |_| |___| |_|   |_|    |_| \\_\\___|____/|_|\\_\\",
]


def ensure_output_dir(path: str | Path) -> Path:
    """Create the target directory tree when it does not already exist."""
    output_path = Path(path)
    output_path.mkdir(parents=True, exist_ok=True)
    return output_path


def remove_file_if_exists(path: str | Path) -> bool:
    """Remove a file if present and report whether it was deleted."""
    target = Path(path)
    if not target.exists() or not target.is_file():
        return False

    for attempt in range(5):
        try:
            target.unlink()
            return True
        except PermissionError:
            try:
                os.chmod(target, stat.S_IWRITE)
            except OSError:
                pass
            time.sleep(0.2 * (attempt + 1))

    return not target.exists()


def _handle_remove_error(func, path, exc_info) -> None:
    """Best-effort retry for read-only files encountered during recursive removal."""
    try:
        os.chmod(path, stat.S_IWRITE)
        func(path)
    except OSError:
        pass


def remove_dir_if_exists(path: str | Path) -> bool:
    """Remove a directory tree if present and report whether it was deleted."""
    target = Path(path)
    if not target.exists() or not target.is_dir():
        return False

    for attempt in range(6):
        try:
            shutil.rmtree(target, onerror=_handle_remove_error)
            return True
        except PermissionError:
            time.sleep(0.35 * (attempt + 1))

    return not target.exists()


def save_json(data, filepath: str | Path) -> None:
    """Persist a JSON document using UTF-8 and stable indentation."""
    with Path(filepath).open("w", encoding="utf-8") as file_handle:
        json.dump(data, file_handle, indent=2, ensure_ascii=False)


def save_csv(
    rows: list[dict],
    filepath: str | Path,
    fieldnames: list[str] | None = None,
) -> None:
    """Persist a CSV file, optionally using explicit field order."""
    csv_path = Path(filepath)

    if not rows and not fieldnames:
        csv_path.touch()
        return

    effective_fieldnames = fieldnames or list(rows[0].keys())

    with csv_path.open("w", newline="", encoding="utf-8") as file_handle:
        writer = csv.DictWriter(file_handle, fieldnames=effective_fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def get_timestamp() -> str:
    """Return a filesystem-safe timestamp for artifacts and reports."""
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def safe_text(value) -> str:
    """Convert nullable values to string without raising on None."""
    if value is None:
        return ""
    return str(value)


def normalize_entity_severity(value) -> str:
    """Map CrowdStrike entity severity values to a stable human-readable scale."""
    raw = safe_text(value).strip().upper()
    severity_map = {
        "NORMAL": "LOW",
        "INFO": "LOW",
        "LOW": "LOW",
        "MEDIUM": "MEDIUM",
        "HIGH": "HIGH",
        "CRITICAL": "CRITICAL",
    }
    return severity_map.get(raw, raw)


def format_entity_label(entity: dict) -> str:
    """Build a short display label using entity name and type when present."""
    if not entity:
        return ""

    primary_name = safe_text(entity.get("primaryDisplayName"))
    entity_type = safe_text(entity.get("type"))

    if primary_name and entity_type:
        return f"{primary_name} ({entity_type})"
    if primary_name:
        return primary_name
    if entity_type:
        return entity_type
    return ""


def build_falcon_entity_link(base_url: str, entity: dict) -> str:
    """Build the default Falcon risk page for an entity."""
    entity_id = safe_text(entity.get("entityId"))

    if not entity_id:
        return ""

    console_base_url = resolve_falcon_console_base_url(base_url)
    return f"{console_base_url}/identity-protection/entities/{entity_id}/risk"


def build_falcon_entity_page_link(base_url: str, entity: dict, page: str = "risk") -> str:
    """Build a Falcon entity link targeting a supported console page."""
    entity_id = safe_text(entity.get("entityId"))
    if not entity_id:
        return ""

    console_base_url = resolve_falcon_console_base_url(base_url)
    safe_page = page if page in {"risk", "about"} else "risk"
    return f"{console_base_url}/identity-protection/entities/{entity_id}/{safe_page}"


def resolve_falcon_console_base_url(base_url: str) -> str:
    """Convert a Falcon API base URL into the matching Falcon console URL."""
    raw_base_url = safe_text(base_url).strip()
    if not raw_base_url:
        return "https://falcon.crowdstrike.com"

    if not raw_base_url.startswith(("http://", "https://")):
        raw_base_url = f"https://{raw_base_url}"

    parsed = urlparse(raw_base_url)
    hostname = (parsed.netloc or parsed.path).lower()

    if hostname.startswith("api.us-2."):
        return "https://falcon.us-2.crowdstrike.com"

    if hostname.startswith("api."):
        return "https://falcon.crowdstrike.com"

    if hostname.startswith("falcon.us-2."):
        return "https://falcon.us-2.crowdstrike.com"

    if hostname.startswith("falcon."):
        return "https://falcon.crowdstrike.com"

    return "https://falcon.crowdstrike.com"


def ascii_only() -> bool:
    """Return whether the operator forced plain ASCII console output."""
    return os.getenv("FALCON_CONSOLE_ASCII", "").strip().lower() not in {"", "0", "false", "no"}


def supports_color() -> bool:
    """Return whether ANSI colors should be used for console output."""
    return sys.stdout.isatty() and os.getenv("NO_COLOR") is None


def supports_unicode_output() -> bool:
    """Return whether the current console encoding supports Unicode glyphs."""
    if ascii_only():
        return False

    encoding = (sys.stdout.encoding or "").lower()
    return "utf" in encoding or "65001" in encoding


def color_depth() -> int:
    """Detect how many colors the current terminal can render."""
    if not supports_color():
        return 0

    if os.getenv("COLORTERM", "").strip().lower() in {"truecolor", "24bit"}:
        return 16777216

    term = os.getenv("TERM", "").strip().lower()
    if "direct" in term:
        return 16777216
    if "256color" in term:
        return 256

    return 16


def glyph_set() -> dict:
    """Return the active glyph table for the current console capabilities."""
    return GLYPH_SETS["unicode" if supports_unicode_output() else "ascii"]


def sym(name: str) -> str:
    """Resolve a single glyph by logical name using the active glyph table."""
    return glyph_set().get(name, "")


def rgb_to_256(rgb: tuple[int, int, int]) -> int:
    """Quantize an RGB triplet into the xterm 256-color palette."""
    red, green, blue = rgb

    if max(rgb) - min(rgb) <= 12:
        if red < 8:
            return 16
        if red > 248:
            return 231
        return 232 + round((red - 8) / 247 * 23)

    return (
        16
        + 36 * round(red / 255 * 5)
        + 6 * round(green / 255 * 5)
        + round(blue / 255 * 5)
    )


def active_theme() -> str:
    """Return the console theme requested by the operator, or the project default."""
    requested = os.getenv("FALCON_CONSOLE_THEME", "").strip().lower()
    return requested if requested in THEMES else DEFAULT_THEME


def theme_roles() -> dict:
    """Return the role table of the active theme."""
    return THEMES[active_theme()]["roles"]


def resolve_role(color: str) -> str:
    """Translate a legacy color name into its theme role, leaving roles untouched."""
    return ROLE_ALIASES.get(color, color)


def theme_gradient() -> tuple[str, str]:
    """Return the role pair used for structural gradients in the active theme."""
    return THEMES[active_theme()]["gradient"]


def theme_brand_gradient() -> tuple[str, str]:
    """Return the role pair used for brand and banner gradients in the active theme."""
    return THEMES[active_theme()]["gradient_brand"]


def fg_code(color: str) -> str:
    """Build the ANSI foreground escape for a palette color at the detected depth."""
    depth = color_depth()
    if depth == 0:
        return ""

    entry = theme_roles().get(resolve_role(color))
    if entry is None:
        return ANSI_CODES.get(color, "")

    rgb, legacy_code = entry

    if depth >= 16777216:
        return f"\033[38;2;{rgb[0]};{rgb[1]};{rgb[2]}m"
    if depth >= 256:
        return f"\033[38;5;{rgb_to_256(rgb)}m"

    return f"\033[{legacy_code}m"


def rgb_escape(rgb: tuple[int, int, int]) -> str:
    """Build a foreground escape for an exact RGB triplet, when the depth allows it."""
    depth = color_depth()

    if depth >= 16777216:
        return f"\033[38;2;{rgb[0]};{rgb[1]};{rgb[2]}m"
    if depth >= 256:
        return f"\033[38;5;{rgb_to_256(rgb)}m"

    # Con 16 colores no hay forma de expresar un RGB arbitrario.
    return ""


def palette_rgb(color: str) -> tuple[int, int, int]:
    """Return the reference RGB triplet declared for a palette color or role."""
    roles = theme_roles()
    entry = roles.get(resolve_role(color))
    if entry is None:
        return roles[GRADIENT_START][0]
    return entry[0]


def colorize(text: str, color: str, bold: bool = False) -> str:
    """Apply ANSI color and optional bold formatting when supported."""
    if not supports_color() or not text:
        return text

    prefix = fg_code(color)
    if bold:
        prefix = ANSI_CODES["bold"] + prefix

    if not prefix:
        return text

    return f"{prefix}{text}{ANSI_CODES['reset']}"


def colorize_rgb(
    text: str,
    rgb: tuple[int, int, int],
    bold: bool = False,
    fallback: str = GRADIENT_START,
) -> str:
    """Paint text with an exact RGB color, degrading to a palette color on 16-color terminals."""
    if not supports_color() or not text:
        return text

    escape = rgb_escape(rgb)
    if not escape:
        return colorize(text, fallback, bold=bold)

    prefix = (ANSI_CODES["bold"] if bold else "") + escape
    return f"{prefix}{text}{ANSI_CODES['reset']}"


def blend_rgb(
    start: tuple[int, int, int],
    end: tuple[int, int, int],
    ratio: float,
) -> tuple[int, int, int]:
    """Interpolate linearly between two RGB triplets."""
    clamped = max(0.0, min(1.0, ratio))
    return tuple(round(a + (b - a) * clamped) for a, b in zip(start, end))


def colorize_gradient(
    text: str,
    start: str | None = None,
    end: str | None = None,
    bold: bool = False,
) -> str:
    """Paint text with a per-character gradient, defaulting to the theme's own ramp."""
    if not supports_color() or not text:
        return text

    default_start, default_end = theme_gradient()
    start = start or default_start
    end = end or default_end

    if color_depth() <= 16:
        return colorize(text, start, bold=bold)

    start_rgb = palette_rgb(start)
    end_rgb = palette_rgb(end)
    span = max(1, len(text) - 1)
    bold_prefix = ANSI_CODES["bold"] if bold else ""

    chunks = []
    for index, char in enumerate(text):
        if char == " ":
            chunks.append(char)
            continue

        escape = rgb_escape(blend_rgb(start_rgb, end_rgb, index / span))
        chunks.append(f"{bold_prefix}{escape}{char}")

    return "".join(chunks) + ANSI_CODES["reset"]


def console_width(default: int = 96) -> int:
    """Return a safe terminal width for framed console output."""
    detected = shutil.get_terminal_size((default, 20)).columns
    return max(72, min(detected, 108))


def glyph(unicode_text: str, ascii_text: str) -> str:
    """Choose a Unicode glyph when supported, otherwise use ASCII fallback."""
    return unicode_text if supports_unicode_output() else ascii_text


def make_rule(width: int = 42, char: str = "") -> str:
    """Build a decorative horizontal rule using the active glyph set."""
    safe_width = max(12, width)
    marker = char or sym("rail_h")
    return marker * safe_width


def make_panel_prefix(label: str) -> str:
    """Render a short cyberpunk-style panel tag."""
    return f"{sym('chip_l')} {label} {sym('chip_r')}"


_RAIL_IS_OPEN = False
_RAIL_COLOR = GRADIENT_START


def rail_prefix() -> str:
    """Return the vertical rail prefix while a section is open."""
    if not _RAIL_IS_OPEN:
        return ""
    return colorize(f"{sym('rail')} ", "frame")


def open_rail(color: str = GRADIENT_START) -> None:
    """Mark the section rail as active so following rows are attached to it."""
    global _RAIL_IS_OPEN, _RAIL_COLOR
    _RAIL_IS_OPEN = True
    _RAIL_COLOR = color


def close_rail() -> None:
    """Close the active section rail, if any, with an elbow that fades out."""
    global _RAIL_IS_OPEN
    if not _RAIL_IS_OPEN:
        return

    _RAIL_IS_OPEN = False
    print(
        colorize(sym("rail_close"), "frame")
        + colorize_gradient(sym("rail_h") * 6, _RAIL_COLOR, "frame")
    )


# El pipeline no expone un cierre explicito de consola, por lo que el riel de la
# ultima seccion se cierra al terminar el proceso, incluso si termina por error.
atexit.register(close_rail)


def format_runtime() -> str:
    """Return elapsed runtime in HH:MM:SS since console session start."""
    elapsed = datetime.now() - SESSION_BOOT_TIME
    total_seconds = max(0, int(elapsed.total_seconds()))
    hours, remainder = divmod(total_seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def build_trace_code(seed_text: str) -> str:
    """Build a compact pseudo-trace identifier for visual console context."""
    seed = sum((index + 1) * ord(char) for index, char in enumerate(seed_text.upper()))
    block_a = seed & 0xFFFF
    block_b = (seed * 3 + len(seed_text) * 97) & 0xFFFF
    block_c = (seed * 7 + 0x3716) & 0xFFFF
    return f"{block_a:04X}:{block_b:04X}:{block_c:04X}"


def fit_text(text: str, width: int) -> str:
    """Fit plain text into a console panel width with a compact ellipsis."""
    clean = safe_text(text)
    if len(clean) <= width:
        return clean
    if width <= 3:
        return clean[:width]
    return clean[: width - 3] + "..."


def center_text(text: str, width: int) -> str:
    """Center text inside a fixed-width console panel."""
    return fit_text(text, width).center(width)


def box_row(text: str, width: int) -> str:
    """Render one framed row using the current console glyph set."""
    left = sym("frame_v")
    right = sym("frame_v")
    inner_width = max(10, width - 4)
    payload = fit_text(text, inner_width).ljust(inner_width)
    return f"{left} {payload} {right}"


def box_center_row(text: str, width: int) -> str:
    """Render one centered framed row."""
    inner_width = max(10, width - 4)
    return f"{sym('frame_v')} {center_text(text, inner_width)} {sym('frame_v')}"


def print_box_row(
    text: str,
    width: int,
    text_color: str = "muted",
    bold: bool = False,
    frame_color: str = "frame",
) -> None:
    """Print a framed row while keeping the frame color stable."""
    inner_width = max(10, width - 4)
    payload = fit_text(text, inner_width).ljust(inner_width)
    print(
        colorize(f"{sym('frame_v')} ", frame_color)
        + colorize(payload, text_color, bold=bold)
        + colorize(f" {sym('frame_v')}", frame_color)
    )


def print_box_center_row(
    text: str,
    width: int,
    text_color: str = "muted",
    bold: bool = False,
    frame_color: str = "frame",
    painter=None,
) -> None:
    """Print a centered framed row, optionally delegating the paint to a custom callable."""
    inner_width = max(10, width - 4)
    payload = center_text(text, inner_width)
    body = painter(payload) if painter else colorize(payload, text_color, bold=bold)
    print(
        colorize(f"{sym('frame_v')} ", frame_color)
        + body
        + colorize(f" {sym('frame_v')}", frame_color)
    )


def box_border(width: int, top: bool) -> str:
    """Render the top or bottom border for a framed panel."""
    horizontal = sym("frame_h") * max(10, width - 2)
    if top:
        return f"{sym('frame_tl')}{horizontal}{sym('frame_tr')}"
    return f"{sym('frame_bl')}{horizontal}{sym('frame_br')}"


def resolve_section_theme(title: str) -> tuple[str, str, str]:
    """Map a section title to its visual theme and display label."""
    normalized = safe_text(title).strip().lower()
    return SECTION_THEMES.get(normalized, ("PANEL", safe_text(title).upper(), "accent"))


def build_status_chip(text: str, width: int = 6) -> str:
    """Render a fixed-width status chip for aligned console rows."""
    payload = safe_text(text)[:width].ljust(width)
    return f"{sym('chip_l')} {payload} {sym('chip_r')}"


def resolve_flow_color(label: str) -> str:
    """Return the display color associated with a pipeline flow label."""
    normalized = safe_text(label).strip().lower()
    color_map = {
        "discovery": "accent",
        "detail": "accent_alt",
        "render final": "brand",
        "pipeline": "accent",
        "resumen final": "brand",
    }
    return color_map.get(normalized, "accent")


def print_banner(title: str, subtitle: str = "") -> None:
    """Render the top-level banner shown at the beginning of execution."""
    close_rail()
    width = console_width()
    separator = sym("sep")
    brand = (
        "  "
        + colorize_gradient(sym("ramp"), "frame", GRADIENT_START, bold=True)
        + colorize(" M E R C U R Y ", "accent", bold=True)
        + colorize_gradient(sym("ramp_rev"), GRADIENT_START, "frame", bold=True)
        + colorize(f"  {separator}  IDENTITY RISK SEQUENCE", "brand", bold=True)
        + colorize(f"  {separator}  MSSP CYBER OPS", "frame")
    )
    print(brand)
    print(colorize(box_border(width, top=True), "frame"))

    # Gradiente vertical sobre el figlet: cada linea toma un tramo de la rampa.
    # Se prefiere sobre un gradiente horizontal porque los trazos del figlet son
    # delgados y el cambio de color por caracter se ve ruidoso. Aqui se usa la
    # rampa de marca, mas dramatica que la estructural.
    brand_start, brand_end = theme_brand_gradient()
    start_rgb = palette_rgb(brand_start)
    end_rgb = palette_rgb(brand_end)
    steps = max(1, len(MISSION_BANNER) - 1)
    for index, line in enumerate(MISSION_BANNER):
        line_rgb = blend_rgb(start_rgb, end_rgb, index / steps)
        print_box_center_row(
            line,
            width,
            painter=lambda payload, rgb=line_rgb: colorize_rgb(payload, rgb, bold=True),
        )
    print_box_center_row(
        f"IDENTITY PROTECTION TELEMETRY  {separator}  RISK ATTENTION PIPELINE",
        width,
        "brand",
        bold=True,
    )
    print_box_center_row(
        f"DISCOVER {sym('flow')} PARSE {sym('flow')} CORRELATE "
        f"{sym('flow')} PRIORITIZE {sym('flow')} REPORT",
        width,
        "accent",
        bold=True,
    )
    print(colorize(box_row(sym("frame_h") * (width - 4), width), "frame"))

    arrow = sym("flow")
    print_box_row(
        f" SESSION {arrow} {fit_text(title, 46)}   RUNTIME {arrow} {format_runtime()} ",
        width,
        "emphasis",
        bold=True,
    )
    print_box_row(
        f" TARGET  {arrow} {fit_text(subtitle or 'not-set', 46)}   "
        f"TRACE   {arrow} {build_trace_code(title)} ",
        width,
        "muted",
    )
    print_box_row(
        f" AUTHOR  {arrow} Bryan Varela Vargas   AKA {arrow} W4rded ",
        width,
        "frame",
    )
    print(colorize(box_border(width, top=False), "frame"))


def print_section(title: str, subtitle: str = "") -> None:
    """Render a section header that opens a vertical rail for its rows."""
    close_rail()
    print()
    width = console_width()
    phase_label, display_title, color = resolve_section_theme(title)
    trace = build_trace_code(display_title)

    head_plain = (
        f"{sym('rail_open')}{sym('rail_h')}{sym('section_mark')} "
        f"{phase_label} {sym('flow')} {display_title} "
    )
    tail_plain = f" {sym('trace_l')}{trace}{sym('trace_r')}"
    rule_width = max(4, width - len(head_plain) - len(tail_plain))

    head = (
        colorize(f"{sym('rail_open')}{sym('rail_h')}", "frame")
        + colorize(sym("section_mark"), "brand", bold=True)
        + colorize(f" {phase_label} ", "brand", bold=True)
        + colorize(sym("flow"), "accent_alt", bold=True)
        + colorize(f" {display_title} ", color, bold=True)
    )
    print(
        head
        + colorize_gradient(sym("rail_h") * rule_width, "frame", color)
        + colorize(tail_plain, "muted")
    )

    open_rail(color)
    if subtitle:
        print(
            rail_prefix()
            + colorize(f"{sym('bullet')} {fit_text(subtitle, width - 6)}", "muted")
        )


def print_status(label: str, message: str, tone: str = "info") -> None:
    """Render a one-line status message using a severity color and marker."""
    tone_color = TONE_COLORS.get(tone, "accent")
    marker = sym(f"tone_{tone}") or sym("tone_info")
    tone_label = TONE_LABELS.get(tone, "SIGNAL")

    chip = colorize(build_status_chip(tone_label), tone_color, bold=True)
    label_block = colorize(
        fit_text(label, STATUS_LABEL_WIDTH).ljust(STATUS_LABEL_WIDTH),
        "muted",
    )
    print(
        rail_prefix()
        + colorize(marker, tone_color, bold=True)
        + f" {chip} {label_block} "
        + colorize(sym("field"), "frame")
        + f" {message}"
    )


def meter_parts(current: int, total: int, width: int) -> tuple[str, str, str, float]:
    """Split a progress ratio into full blocks, a partial block and the empty tail."""
    if total <= 0:
        total = 1

    ratio = max(0.0, min(1.0, current / total))
    exact = ratio * width
    full_count = min(width, int(exact))
    partials = sym("meter_partials")

    partial = ""
    if full_count < width and len(partials) > 1:
        step = int((exact - full_count) * (len(partials) - 1))
        if step > 0:
            partial = partials[step]

    # Una pagina con datos nunca debe verse como una barra completamente vacia.
    if current > 0 and full_count == 0 and not partial:
        partial = partials[1] if len(partials) > 1 else sym("meter_full")

    empty_count = max(0, width - full_count - (1 if partial else 0))
    return (
        sym("meter_full") * full_count,
        partial,
        sym("meter_empty") * empty_count,
        ratio,
    )


def build_meter(current: int, total: int, width: int = 18) -> str:
    """Build a compact progress bar for paginated fetch operations."""
    filled, partial, empty, _ = meter_parts(current, total, width)
    return f"{filled}{partial}{empty}"


def print_progress(
    label: str,
    page_number: int,
    nodes_in_page: int,
    page_size: int,
    total_nodes: int,
) -> None:
    """Render progress feedback for paginated CrowdStrike GraphQL phases."""
    flow_color = resolve_flow_color(label)
    filled, partial, empty, ratio = meter_parts(
        nodes_in_page,
        page_size,
        PROGRESS_METER_WIDTH,
    )

    meter_text = (
        colorize(sym("meter_l"), "frame")
        + colorize_gradient(filled, GRADIENT_START, flow_color, bold=True)
        + colorize(partial, flow_color, bold=True)
        + colorize(empty, "frame")
        + colorize(sym("meter_r"), "frame")
    )
    label_block = colorize(
        fit_text(label.upper(), PROGRESS_LABEL_WIDTH).ljust(PROGRESS_LABEL_WIDTH),
        flow_color,
        bold=True,
    )
    percent_text = colorize(f"{round(ratio * 100):3d}%", "emphasis", bold=True)
    page_text = colorize(f"{sym('lbl_page')}{page_number:02d}", "data", bold=True)
    nodes_text = colorize(f"{sym('lbl_delta')}{nodes_in_page}", "ok", bold=True)
    total_text = colorize(f"{sym('lbl_sigma')}{total_nodes}", "muted")

    print(
        rail_prefix()
        + colorize(sym("flow"), flow_color, bold=True)
        + f" {label_block} {meter_text} {percent_text}  "
        + f"{page_text} {nodes_text} {total_text}"
    )


def print_metric_list(title: str, items: list[tuple[str, str]], tone: str = "success") -> None:
    """Render a short key-value summary block in the console."""
    print_section(title)
    max_label = max((len(label) for label, _ in items), default=0)
    for label, value in items:
        padded = f"{label}:".ljust(max_label + 1)
        print_status(padded, value, tone)

    if title.strip().lower() == "resumen final":
        close_rail()
        width = console_width()
        separator = sym("sep")
        footer = (
            f"SEQUENCE COMPLETE  {separator}  runtime={format_runtime()}  "
            f"{separator}  trace={build_trace_code(title)}  {separator}  report-ready"
        )
        print(colorize(box_border(width, top=True), "brand", bold=True))
        print_box_center_row(
            footer,
            width,
            "ok",
            bold=True,
            frame_color="brand",
        )
        print(colorize(box_border(width, top=False), "brand", bold=True))
