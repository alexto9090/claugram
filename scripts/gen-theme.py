"""Generate ClauGram's embedded dark theme from upstream's night theme.

Reads Telegram/Resources/night.tdesktop-theme (467 explicit tokens; a theme
file must stay complete because unset tokens fall back to the compiled LIGHT
palette) and writes Telegram/Resources/claugram-night.tdesktop-theme with the
ClauGram identity: charcoal surfaces with a violet tint and the emerald brand
accent, per the Charm-Crush-style guide in Desktop/ClauGram/colors_ui-ux.

Transformation, in priority order per token:
  1. EXPLICIT       - hand-picked values for the tokens that define the look.
  2. KEEP_PREFIXES  - semantic families left untouched (premium gradients,
                      reds, peer colors ride through the hue filters anyway).
  3. Ink rule       - near-white *Active* tokens become dark ink: the accent
                      is light, so text on it must be dark (the guide's OKAY
                      banner is black-on-emerald).
  4. Accent rule    - saturated bright blues (hue 185-235) -> emerald family.
  5. Surface rule   - dark desaturated blues (hue 185-235) -> violet charcoal.
  6. Anything else passes through unchanged.

Deterministic output: fixed zip timestamps, so reruns produce identical bytes
and the theme cache (keyed on crc32 of the file) only invalidates on a real
change. Run from the repository root:  python scripts/gen-theme.py
"""
import colorsys
import io
import os
import re
import sys
import zipfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO, "Telegram", "Resources", "night.tdesktop-theme")
DST = os.path.join(REPO, "Telegram", "Resources", "claugram-night.tdesktop-theme")

ACCENT_HUE = 161 / 360.0          # 12c78f
SURFACE_HUE = 248 / 360.0         # 1a1a22 family
BLUE_HUE = (185 / 360.0, 238 / 360.0)

INK = "0e1613"

EXPLICIT = {
    # Core surfaces and text (Crush charcoal + light gray).
    "windowBg": "1a1a22",
    "windowBgOver": "232230",
    "windowBgRipple": "2a2837",
    "windowFg": "dfdfe5",
    "windowFgOver": "e6e5ec",
    "windowSubTextFg": "706f7b",
    "windowSubTextFgOver": "7f7e8b",
    "windowBoldFg": "ededf2",
    "windowBoldFgOver": "f2f1f6",
    # Brand accent surfaces. Text on them is dark ink: the emerald is light,
    # and the guide itself puts black text on its green banner.
    "windowBgActive": "12c78f",
    "windowFgActive": INK,
    "windowActiveTextFg": "2be3ad",
    "activeButtonBg": "12c78f",
    "activeButtonBgOver": "0fb582",
    "activeButtonBgRipple": "0da173",
    "activeButtonFg": INK,
    "activeButtonFgOver": INK,
    "activeButtonSecondaryFg": "0a3a2a",
    "activeButtonSecondaryFgOver": "0a3a2a",
    "activeLineFg": "12c78f",
    "activeLineFgError": "e46f6f",
    "lightButtonBg": "1a1a22",
    "lightButtonBgOver": "1f2b27",
    "lightButtonBgRipple": "254237",
    "lightButtonFg": "2be3ad",
    "lightButtonFgOver": "2be3ad",
    "filterInputBorderFg": "12c78f",
    # Chat list.
    "dialogsBgActive": "12c78f",
    "dialogsNameFgActive": INK,
    "dialogsChatIconFgActive": INK,
    "dialogsTextFgActive": "13372a",
    "dialogsDateFgActive": "155741",
    "dialogsUnreadBg": "12c78f",
    "dialogsUnreadBgActive": "0e1613",
    "dialogsUnreadFg": INK,
    "dialogsUnreadFgActive": "2be3ad",
    "dialogsUnreadBgMuted": "3a3946",
    "dialogsUnreadBgMutedActive": "1d2d26",
    # Message bubbles: incoming on elevated charcoal, outgoing emerald-tinted.
    "msgInBg": "232230",
    "msgInBgSelected": "2e2c40",
    "msgOutBg": "16352b",
    "msgOutBgSelected": "1d4436",
    "msgFileInBg": "12c78f",
    "msgFileOutBg": "12c78f",
    "historyOutIconFg": "2be3ad",
    "historyOutIconFgSelected": "35f0b9",
    # Intro / cover surfaces carry the secondary violet from the guide.
    "introCoverTopBg": "6e5cfe",
    "introCoverBottomBg": "4f3ed6",
    # Composition area.
    "historyComposeAreaBg": "1f1e29",
    "historySendIconFg": "12c78f",
    "historySendIconFgOver": "2be3ad",
}

KEEP_PREFIXES = ("premium", "gift", "boxTextFgGood", "boxTextFgError")

LINE_RE = re.compile(
    r"^(?P<name>[a-zA-Z0-9_]+):\s*(?P<value>#[0-9a-fA-F]{6,8}|[a-zA-Z0-9_]+)"
    r"\s*;(?P<rest>.*)$")


def transform_hex(name, rgb_hex):
    r = int(rgb_hex[0:2], 16) / 255.0
    g = int(rgb_hex[2:4], 16) / 255.0
    b = int(rgb_hex[4:6], 16) / 255.0
    h, s, v = colorsys.rgb_to_hsv(r, g, b)

    if "Active" in name and s < 0.2 and v > 0.8:
        return INK
    if not (BLUE_HUE[0] <= h <= BLUE_HUE[1]):
        return rgb_hex
    if s >= 0.35 and v >= 0.45:
        h2, s2, v2 = ACCENT_HUE, s, v
    else:
        h2, s2, v2 = SURFACE_HUE, min(s * 0.55, 0.30), v
    r2, g2, b2 = colorsys.hsv_to_rgb(h2, s2, v2)
    return f"{round(r2 * 255):02x}{round(g2 * 255):02x}{round(b2 * 255):02x}"


def transform_line(line):
    m = LINE_RE.match(line)
    if not m:
        return line
    name, value, rest = m.group("name"), m.group("value"), m.group("rest")
    if not value.startswith("#"):
        return line
    if any(name.startswith(p) for p in KEEP_PREFIXES):
        return line
    rgb, alpha = value[1:7].lower(), value[7:9].lower()
    out = EXPLICIT.get(name) or transform_hex(name, rgb)
    return f"{name}: #{out}{alpha};{rest}"


def main():
    with zipfile.ZipFile(SRC) as src:
        colors = src.read("colors.tdesktop-theme").decode("utf-8")
        background = src.read("background.png")

    header = (
        "// ClauGram night theme. GENERATED by scripts/gen-theme.py from\n"
        "// upstream's night.tdesktop-theme - edit the generator, not this "
        "file.\n")
    out_lines = [transform_line(l) for l in colors.splitlines()]
    out_colors = header + "\n".join(out_lines) + "\n"

    used = [n for n in EXPLICIT if re.search(rf"^{n}:", colors, re.M)]
    missing = sorted(set(EXPLICIT) - set(used))
    if missing:
        print("explicit tokens NOT present in the night base "
              "(will fall back to compiled light defaults!):")
        for n in missing:
            print(f"  {n}")

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as dst:
        stamp = (1980, 1, 1, 0, 0, 0)
        info = zipfile.ZipInfo("colors.tdesktop-theme", date_time=stamp)
        dst.writestr(info, out_colors)
        info = zipfile.ZipInfo("background.png", date_time=stamp)
        dst.writestr(info, background)
    with open(DST, "wb") as f:
        f.write(buffer.getvalue())

    changed = sum(
        1 for a, b in zip(colors.splitlines(), out_lines) if a != b)
    print(f"{DST}")
    print(f"{changed} of {len(out_lines)} lines changed, "
          f"{len(used)} explicit, {len(missing)} explicit missing from base")
    return 0


if __name__ == "__main__":
    sys.exit(main())
