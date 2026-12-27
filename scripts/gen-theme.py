"""Generate ClauGram's embedded themes from upstream's theme files.

Two profiles, one engine:

  night <- night.tdesktop-theme        (467 tokens)
  day   <- day-custom-base.tdesktop-theme (543 tokens)

A theme file must stay COMPLETE: tokens it does not define fall back to the
compiled *light* palette. That is why each profile derives from upstream's
fullest file of that kind rather than being written from scratch, and why
day-custom-base is the day base instead of day-blue (369 tokens, and it
defines no sideBar* at all - which is exactly why the folders strip stayed
dark blue in light mode).

Transformation, in priority order per token:
  1. EXPLICIT       - hand-picked values that define the ClauGram look.
  2. KEEP_PREFIXES  - semantic families left untouched (premium gradients,
                      gift colors; reds and peer colors ride through the hue
                      filters anyway).
  3. Ink rule       - near-white *Active* tokens become dark ink: the accent
                      is a light emerald, so text on it must be dark (the
                      guide's OKAY banner is black-on-emerald, and white on
                      #12C78F is 2.2:1, which fails AA).
  4. Accent rule    - saturated blues (hue 185-235) -> emerald family.
  5. Surface rule   - desaturated blues -> violet-charcoal family.
  6. Anything else passes through unchanged.

Deterministic output: fixed zip timestamps, so reruns produce identical bytes
and the theme cache (keyed on crc32 of the file) only invalidates on a real
change. Run from anywhere:  python scripts/gen-theme.py [night|day]
"""
import colorsys
import io
import os
import re
import sys
import zipfile

from PIL import Image

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESOURCES = os.path.join(REPO, "Telegram", "Resources")

ACCENT_HUE = 161 / 360.0          # 12c78f
SURFACE_HUE = 248 / 360.0         # 1a1a22 family
BLUE_HUE = (185 / 360.0, 238 / 360.0)

INK = "0e1613"                    # text that sits on the emerald accent

# The official Charmtone palette from the design guide. Pepper is the dark
# theme's base and is deliberately unused here.
JULEP = "00ffb2"                  # brightest mint - fills and dark-theme text
BOK = "68ffd6"                    # lighter mint - hovers, online badge
CHARPLE = "6b50ff"                # violet - secondary accent
DOLLY = "ff60ff"                  # magenta - tertiary accent
# Blush (lighter magenta) has no natural home in the messaging UI yet - it is
# kept documented for future accents. SMOKE is the light gray.
SMOKE = "bfbcc8"

KEEP_PREFIXES = ("premium", "gift", "boxTextFgGood", "boxTextFgError")

NIGHT_EXPLICIT = {
    # Core surfaces and text. Pepper is the guide's official dark background;
    # White carries primary text and Smoke plays its real Charmtone role here,
    # secondary text over dark.
    "windowBg": "201f26",
    "windowBgOver": "2a2933",
    "windowBgRipple": "34323f",
    "windowFg": "ffffff",
    "windowFgOver": "ffffff",
    "windowSubTextFg": SMOKE,
    "windowSubTextFgOver": "cccad4",
    "windowBoldFg": "ffffff",
    "windowBoldFgOver": "ffffff",
    # Brand accent surfaces. Links use Bok, the light mint, brighter than the
    # emerald fills so they read on Pepper.
    "windowBgActive": "12c78f",
    "windowFgActive": INK,
    "windowActiveTextFg": BOK,
    "activeButtonBg": "12c78f",
    "activeButtonBgOver": "0fb582",
    "activeButtonBgRipple": "0da173",
    "activeButtonFg": INK,
    "activeButtonFgOver": INK,
    "activeButtonSecondaryFg": "0a3a2a",
    "activeButtonSecondaryFgOver": "0a3a2a",
    "activeLineFg": "12c78f",
    "activeLineFgError": "e46f6f",
    "lightButtonBg": "201f26",
    "lightButtonBgOver": "24332c",
    "lightButtonBgRipple": "2a4a3c",
    "lightButtonFg": BOK,
    "lightButtonFgOver": BOK,
    "filterInputBorderFg": "12c78f",
    # Window chrome and the folders strip: one step deeper than Pepper.
    "titleBg": "1a1920",
    "titleBgActive": "201f26",
    "titleFg": SMOKE,
    "titleFgActive": "ffffff",
    "sideBarBg": "1a1920",
    "sideBarBgActive": "201f26",
    "sideBarBgRipple": "2a2933",
    "sideBarTextFg": SMOKE,
    "sideBarTextFgActive": BOK,
    "sideBarIconFg": "9a98a8",
    "sideBarIconFgActive": BOK,
    # Folder badges share the same one-fg-for-both shape as the chat list.
    "sideBarBadgeBg": "0a7d58",
    "sideBarBadgeBgMuted": "4a4856",
    "sideBarBadgeFg": "ffffff",
    # Chat list.
    "dialogsBgActive": "12c78f",
    "dialogsNameFgActive": INK,
    "dialogsChatIconFgActive": INK,
    "dialogsTextFgActive": "13372a",
    "dialogsDateFgActive": "155741",
    # Unread badges. One fg serves BOTH the normal and the muted badge
    # (unread_badge_paint.cpp picks by active/over only), and the muted one is
    # a deliberately quiet dark grey - so the text has to be white, and the
    # normal badge takes the deep emerald that carries white at ~5.1:1. The
    # bright #12c78f stays everywhere else; only the badge fill deepens.
    "dialogsUnreadBg": "0a7d58",
    "dialogsUnreadBgActive": "0e1613",
    "dialogsUnreadFg": "ffffff",
    "dialogsUnreadFgActive": BOK,
    "dialogsUnreadBgMuted": "3a3946",
    "dialogsUnreadBgMutedActive": "1d2d26",
    "dialogsOnlineBadgeFg": JULEP,
    # Service pill text and inline bot-keyboard button labels. Both alias
    # windowFgActive in the base, which we set to dark INK for text on the
    # emerald accent - but these sit on the dark service pill, so they need
    # to stay light. Breaking the alias here fixes both.
    "msgServiceFg": "ffffff",
    # Message bubbles.
    "msgInBg": "2a2933",
    "msgInBgSelected": "3a3746",
    "msgOutBg": "16352b",
    "msgOutBgSelected": "1d4436",
    "msgFileInBg": "12c78f",
    "msgFileOutBg": "12c78f",
    "historyOutIconFg": BOK,
    "historyOutIconFgSelected": "8ff0d4",
    # Intro / cover surfaces carry the secondary violet from the guide.
    "introCoverTopBg": "6e5cfe",
    "introCoverBottomBg": "4f3ed6",
    # Composition area.
    "historyComposeAreaBg": "25242e",
    "historySendIconFg": "12c78f",
    "historySendIconFgOver": BOK,
    # Separators and strokes: dark siblings of the surfaces. Smoke itself is
    # too bright for hairlines on Pepper - here it is text, not borders.
    "menuSeparatorFg": "2f2e3a",
    "inputBorderFg": "3a3946",
    "checkboxFg": "4a4856",
    "menuIconFg": "9a98a8",
    "menuIconFgOver": SMOKE,
    # Scrollbars: translucent Smoke, visible over Pepper.
    "scrollBarBg": "bfbcc847",
    "scrollBarBgOver": "bfbcc870",
    "scrollBg": "bfbcc814",
    "scrollBgOver": "bfbcc826",
    # These alias windowFgActive but never land on the accent: they paint on
    # dark media surfaces, dark overlays or the red close/YouTube buttons, in
    # both themes. With windowFgActive set to dark ink they inherited it and
    # went invisible. See DAY_EXPLICIT for the same block.
    "radialFg": "ffffff",
    "stickerPanDeleteFg": "ffffff",
    "historyForwardChooseFg": "ffffff",
    "mediaviewMenuFg": "ffffff",
    "titleButtonCloseFgOver": "ffffff",
    "youtubePlayIconFg": "ffffff",
    # ---- The rest of the Charmtone palette -------------------------------
    # Userpic backgrounds match the day theme (same identity in both modes);
    # group-chat name colours are bright siblings instead, because they sit on
    # the dark incoming bubble where the day theme's sunken NameFg would vanish.
    "historyPeer1UserpicBg": "e26fe2",
    "historyPeer1NameFg": "f08af0",
    "historyPeer2UserpicBg": "5ad9b0",
    "historyPeer2NameFg": BOK,
    "historyPeer3UserpicBg": "8f7bff",
    "historyPeer3NameFg": "a99cff",
    "historyPeer4UserpicBg": "6fd0f5",
    "historyPeer4NameFg": "8fd8f7",
    "historyPeer5UserpicBg": "b694f9",
    "historyPeer5NameFg": "cdb3ff",
    "historyPeer6UserpicBg": "ff8fd0",
    "historyPeer6NameFg": "ff9fd6",
    "historyPeer7UserpicBg": "7ee8c8",
    "historyPeer7NameFg": "8ff0d4",
    "historyPeer8UserpicBg": "ffa46b",
    "historyPeer8NameFg": "ffb37e",
    # File chips, settings icons and premium gradient: identical to day - one
    # identity across both modes.
    "msgFile1Bg": "8f7bff",
    "msgFile2Bg": "5ad9b0",
    "msgFile3Bg": "e26fe2",
    "msgFile4Bg": "ffa46b",
    "premiumButtonBg1": CHARPLE,
    "premiumButtonBg2": "a855ff",
    "premiumButtonBg3": DOLLY,
    "premiumIconBg1": CHARPLE,
    "premiumIconBg2": DOLLY,
    "premiumIconBg3": "12c78f",
    "settingsIconBg1": "e26fe2",
    "settingsIconBg2": "12c78f",
    "settingsIconBg3": "ffa46b",
    "settingsIconBg4": "6fd0f5",
    "settingsIconBg5": CHARPLE,
    "settingsIconBg6": "a855ff",
    "settingsIconBg8": "ff8fd0",
    "settingsIconBgArchive": "56545f",
}

DAY_EXPLICIT = {
    # Core surfaces: near-white carrying a whisper of the violet tint, and
    # the dark theme's charcoal reused as the text colour for symmetry.
    "windowBg": "fbfbfd",
    "windowBgOver": "f1f0f6",
    "windowBgRipple": "e6e4ef",
    "windowFg": "1a1a22",
    "windowFgOver": "1a1a22",
    "windowSubTextFg": "706f7b",
    "windowSubTextFgOver": "5f5e6a",
    "windowBoldFg": "12121a",
    "windowBoldFgOver": "12121a",
    # Brand accent. windowActiveTextFg is NOT the brand emerald: #12C78F on a
    # light background is 2.2:1 and fails AA, so links use a darker emerald
    # (~5.2:1). Text on emerald fills stays dark ink, as in the dark theme.
    "windowBgActive": "12c78f",
    "windowFgActive": INK,
    "windowActiveTextFg": "0a7d58",
    "activeButtonBg": "12c78f",
    "activeButtonBgOver": "0fb582",
    "activeButtonBgRipple": "0da173",
    "activeButtonFg": INK,
    "activeButtonFgOver": INK,
    "activeButtonSecondaryFg": "0a3a2a",
    "activeButtonSecondaryFgOver": "0a3a2a",
    "activeLineFg": "12c78f",
    "lightButtonBg": "fbfbfd",
    "lightButtonBgOver": "e8f7f1",
    "lightButtonBgRipple": "d3efe3",
    "lightButtonFg": "0a7d58",
    "lightButtonFgOver": "0a7d58",
    "filterInputBorderFg": "12c78f",
    # Chat list.
    "dialogsBg": "fbfbfd",
    "dialogsBgOver": "f1f0f6",
    "dialogsRippleBg": "e6e4ef",
    "dialogsBgActive": "12c78f",
    "dialogsNameFgActive": INK,
    "dialogsChatIconFgActive": INK,
    "dialogsTextFgActive": "13372a",
    "dialogsDateFgActive": "155741",
    "dialogsUnreadBg": "12c78f",
    "dialogsUnreadFg": INK,
    "dialogsUnreadBgActive": "0e1613",
    "dialogsUnreadFgActive": "2be3ad",
    "dialogsUnreadBgMuted": "b9b8c4",
    "dialogsUnreadBgMutedActive": "1d5f47",
    # Service pill text and inline bot-keyboard labels sit on the dark
    # service pill in both themes, so they stay light even in day. Same
    # alias-breaking fix as night.
    "msgServiceFg": "ffffff",
    # Message bubbles.
    "msgInBg": "ffffff",
    "msgInBgSelected": "d6f2e6",
    "msgOutBg": "dff7ec",
    "msgOutBgSelected": "c9efde",
    "msgFileInBg": "12c78f",
    "msgFileOutBg": "12c78f",
    "historyOutIconFg": "0a7d58",
    # Window chrome.
    "titleBg": "f1f0f6",
    "titleBgActive": "fbfbfd",
    "titleFg": "706f7b",
    "titleFgActive": "1a1a22",
    # Intro / cover surfaces carry the secondary violet from the guide.
    "introCoverTopBg": "6e5cfe",
    "introCoverBottomBg": "4f3ed6",
    # Composition area.
    "historyComposeAreaBg": "ffffff",
    "historySendIconFg": "12c78f",
    "historySendIconFgOver": "0a7d58",
    # Menus.
    "menuIconFg": "706f7b",
    "menuIconFgOver": "5f5e6a",
    # Dark surfaces that exist in the light theme too - the media viewer, the
    # forward overlay, the red close and YouTube buttons. They alias
    # windowFgActive (dark ink here), so they need spelling out as white.
    "radialFg": "ffffff",
    "stickerPanDeleteFg": "ffffff",
    "historyForwardChooseFg": "ffffff",
    "mediaviewMenuFg": "ffffff",
    "titleButtonCloseFgOver": "ffffff",
    "youtubePlayIconFg": "ffffff",
    # Scrollbars: a mid-grey bar over a charcoal-tinted trough, both
    # translucent so they belong to the same family as the text.
    "scrollBarBg": "6b6a7847",
    "scrollBarBgOver": "6b6a7870",
    "scrollBg": "1a1a2214",
    "scrollBgOver": "1a1a2226",
    # The folders strip. These twelve are root tokens hardcoded to Telegram's
    # dark blue in the LIGHT base palette, and no upstream day theme
    # overrides them - which is why the strip stayed dark.
    "sideBarBg": "efeef5",
    "sideBarBgActive": "fbfbfd",
    "sideBarBgRipple": "e0dfeb",
    "sideBarTextFg": "706f7b",
    "sideBarTextFgActive": "0a7d58",
    "sideBarIconFg": "706f7b",
    "sideBarIconFgActive": "12c78f",
    "sideBarBadgeBg": "12c78f",
    "sideBarBadgeBgMuted": "a9a8b5",
    "sideBarBadgeFg": INK,

    # ---- The rest of the Charmtone palette -------------------------------
    # One accent alone reads as monochrome. These are the token families that
    # are *meant* to be multicoloured, so the guide's violet, magenta and gray
    # land where they carry meaning instead of being sprinkled at random.
    # They sit in upstream's kColorizeIgnoredKeys, so the accent colorizer
    # never touches them - only a theme file can.

    # Smoke: strokes and separators. It is a light gray, so it belongs on
    # borders and dividers, never on body text over a light background.
    "menuSeparatorFg": SMOKE,
    "inputBorderFg": SMOKE,
    "checkboxFg": SMOKE,

    # Charple -> Dolly -> Blush make the premium and gift gradients, which is
    # the one place upstream already expects a three-stop violet-to-pink ramp.
    "premiumButtonBg1": CHARPLE,
    "premiumButtonBg2": "a855ff",
    "premiumButtonBg3": DOLLY,
    "premiumIconBg1": CHARPLE,
    "premiumIconBg2": DOLLY,
    "premiumIconBg3": "12c78f",

    # Avatar colours: the most visible multicoloured surface in a chat list.
    # Backgrounds carry white initials, so each is a mid-tone Charmtone
    # derivative rather than the neon original, and every NameFg is a darker
    # sibling that stays readable on the light bubble background.
    "historyPeer1UserpicBg": "e26fe2",   # magenta
    "historyPeer1NameFg": "b028b0",
    "historyPeer2UserpicBg": "5ad9b0",   # mint
    "historyPeer2NameFg": "0a7d58",
    "historyPeer3UserpicBg": "8f7bff",   # violet
    "historyPeer3NameFg": "5a3fd6",
    "historyPeer4UserpicBg": "6fd0f5",   # sea
    "historyPeer4NameFg": "1c88a8",
    "historyPeer5UserpicBg": "b694f9",   # lavender
    "historyPeer5NameFg": "7442c8",
    "historyPeer6UserpicBg": "ff8fd0",   # pink
    "historyPeer6NameFg": "cd3f86",
    "historyPeer7UserpicBg": "7ee8c8",   # bok mint
    "historyPeer7NameFg": "12907a",
    "historyPeer8UserpicBg": "ffa46b",   # warm counterweight
    "historyPeer8NameFg": "ce671b",

    # File / shared-media chips.
    "msgFile1Bg": "8f7bff",
    "msgFile2Bg": "5ad9b0",
    "msgFile3Bg": "e26fe2",
    "msgFile4Bg": "ffa46b",

    # Settings icons: the other place the palette is visibly on display.
    "settingsIconBg1": "e26fe2",
    "settingsIconBg2": "12c78f",
    "settingsIconBg3": "ffa46b",
    "settingsIconBg4": "6fd0f5",
    "settingsIconBg5": CHARPLE,
    "settingsIconBg6": "a855ff",
    "settingsIconBg8": "ff8fd0",
    "settingsIconBgArchive": "9a98a8",

    # Online presence. A mid emerald rather than Julep's neon, which would
    # glare on a light background.
    "dialogsOnlineBadgeFg": "0fb582",
}

PROFILES = {
    "night": {
        "base": "night.tdesktop-theme",
        "out": "claugram-night.tdesktop-theme",
        "explicit": NIGHT_EXPLICIT,
        # Upstream's night wallpaper is a single pixel (a flat colour). The
        # same four-corner blend as day, in deep tones: emerald, Charple and
        # Dolly barely lifting off Pepper so dark bubbles still read on it.
        # A JPEG replaces the 1x1 PNG; build() swaps the zip member by name.
        "background": {
            "name": "background.jpg",
            "size": 1600,
            "corners": ("1c2f28", "262242", "33202e", "201f26"),
        },
    },
    "day": {
        "base": "day-custom-base.tdesktop-theme",
        "out": "claugram-day.tdesktop-theme",
        "explicit": DAY_EXPLICIT,
        # Four-corner chat wallpaper in the Charmtone family, replacing the
        # green one inherited from upstream. Tinted rather than near-white:
        # incoming bubbles are pure white and need something to sit on, but
        # kept desaturated so message text stays comfortable to read.
        "background": {
            "name": "background.jpg",
            "size": 1600,
            "corners": ("c6ebd9", "d2c8f5", "f5cfe8", "d9e9df"),
        },
    },
}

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


def transform_line(line, explicit):
    m = LINE_RE.match(line)
    if not m:
        return line
    name, value, rest = m.group("name"), m.group("value"), m.group("rest")
    is_hex = value.startswith("#")
    alpha = value[7:9].lower() if is_hex else ""

    out = explicit.get(name)
    if out is not None:
        # An explicit override wins whether the base value is a hex or an
        # alias to another token - that is how we break an alias like
        # msgServiceFg: windowFgActive when the aliased token no longer suits.
        if len(out) == 6:
            out = out + alpha
        return f"{name}: #{out};{rest}"

    # No override: leave aliases untouched, and only recolour hex values.
    if not is_hex:
        return line
    # KEEP_PREFIXES shields semantic families the table does not claim.
    if any(name.startswith(p) for p in KEEP_PREFIXES):
        return line
    return f"{name}: #{transform_hex(name, value[1:7].lower())}{alpha};{rest}"


def make_gradient(spec):
    """Bilinear four-corner gradient, the shape Telegram wallpapers use.

    Computed in floating point and quantised once, with a 4x4 ordered
    (Bayer) dither: the dark corners differ by only a few levels per
    channel, so plain rounding leaves visible bands once the image is
    stretched across a large window. The dither is deterministic, so
    regenerating produces identical bytes.
    """
    import numpy as np

    size = spec["size"]
    corners = np.array([
        [int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in spec["corners"]
    ], dtype=np.float64)
    top_left, top_right, bottom_left, bottom_right = corners

    t = np.linspace(0.0, 1.0, size)
    fy = t[:, None, None]
    fx = t[None, :, None]
    left = top_left + (bottom_left - top_left) * fy
    right = top_right + (bottom_right - top_right) * fy
    rgb = left + (right - left) * fx

    bayer = np.array([[0, 8, 2, 10],
                      [12, 4, 14, 6],
                      [3, 11, 1, 9],
                      [15, 7, 13, 5]], dtype=np.float64)
    threshold = (bayer + 0.5) / 16.0 - 0.5
    tile = np.tile(threshold, (size // 4 + 1, size // 4 + 1))[:size, :size]
    rgb = np.floor(rgb + 0.5 + tile[:, :, None])

    image = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB")
    buffer = io.BytesIO()
    image.save(buffer, "JPEG", quality=92, optimize=True, subsampling=0)
    return buffer.getvalue()


def build(profile_name):
    profile = PROFILES[profile_name]
    src_path = os.path.join(RESOURCES, profile["base"])
    dst_path = os.path.join(RESOURCES, profile["out"])
    explicit = profile["explicit"]

    with zipfile.ZipFile(src_path) as src:
        colors = src.read("colors.tdesktop-theme").decode("utf-8")
        background_name = next(
            n for n in src.namelist() if n != "colors.tdesktop-theme")
        background = src.read(background_name)

    wallpaper = profile.get("background")
    if wallpaper:
        background_name = wallpaper["name"]
        background = make_gradient(wallpaper)

    header = (
        f"// ClauGram {profile_name} theme. GENERATED by scripts/gen-theme.py\n"
        f"// from upstream's {profile['base']} - edit the generator, not this"
        " file.\n")
    out_lines = [transform_line(l, explicit) for l in colors.splitlines()]

    # A base file only carries the tokens upstream chose to override; anything
    # else silently falls back to the compiled LIGHT palette. Explicit tokens
    # the base omits are therefore appended, not dropped - that is how the
    # premium gradients and settings icons get ClauGram colours at all.
    appended = sorted(
        n for n in explicit if not re.search(rf"^{n}:", colors, re.M))
    if appended:
        out_lines.append("")
        out_lines.append("// Tokens absent from the base file, added by"
                         " ClauGram.")
        for name in appended:
            value = explicit[name]
            out_lines.append(f"{name}: #{value};")

    out_colors = header + "\n".join(out_lines) + "\n"

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as dst:
        stamp = (1980, 1, 1, 0, 0, 0)
        dst.writestr(
            zipfile.ZipInfo("colors.tdesktop-theme", date_time=stamp),
            out_colors)
        dst.writestr(
            zipfile.ZipInfo(background_name, date_time=stamp), background)
    with open(dst_path, "wb") as f:
        f.write(buffer.getvalue())

    base_lines = colors.splitlines()
    changed = sum(1 for a, b in zip(base_lines, out_lines) if a != b)
    print(f"{profile['out']}: {len(explicit)} explicit tokens, "
          f"{changed} of {len(base_lines)} base lines changed, "
          f"{len(appended)} appended")
    return 0


def main():
    names = sys.argv[1:] or list(PROFILES)
    unknown = [n for n in names if n not in PROFILES]
    if unknown:
        raise SystemExit(f"unknown profile(s): {', '.join(unknown)}")
    return 1 if sum(build(n) for n in names) else 0


if __name__ == "__main__":
    sys.exit(main())
