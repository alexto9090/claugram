#!/usr/bin/env python3
"""Generate the ClauGram glyph resources that replace Telegram's paper plane.

Source: the 1024x1024 app icon master (default: ../icon1024.png next to the
repository). Its white artwork splits into four connected components: the
ring (discarded), the bird's body, its right wing and the envelope.

Outputs, all drop-in replacements under Telegram/Resources/icons with the
same names, sizes and encoding as upstream (no code or .qrc changes):

  intro_plane_{trace,inner,outer,top}[@2x,@3x].png  welcome cover, 202x143
  intro_qr_plane[@2x,@3x].png                       login QR centre, 35x35
  mac_tray_icon[@2x,@3x].png                        macOS menu bar, 22x22
  tray_monochrome{,_attention,_mute}.svg            Windows/Linux tray, 16x16
  plane_white.svg                                   chat QR centre, 1000x1000

PNG masks follow upstream's encoding: alpha 255 everywhere, the shape as
white-on-black in the colour channels. lib_ui tints them per theme token.

The tray glyph must leave room for the unread dot that tray_win.cpp
(MonochromeWithDot) and the _attention/_mute SVGs draw at cx=3.9 cy=12.7
r=2.2; the generator shrinks the glyph until that area is clear, or fails.

Usage: python scripts/gen-brand-glyphs.py [--master PATH] [--preview DIR]
"""

import argparse
import os
import sys

import cv2
import numpy as np
from PIL import Image

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICONS = os.path.join(REPO, "Telegram", "Resources", "icons")
DEFAULT_MASTER = os.path.join(os.path.dirname(REPO), "icon1024.png")

TRAY_DOT = (3.9, 12.7, 2.2)
TRAY_DOT_CLEARANCE = 0.5          # extra radius kept empty around the dot
SUPERSAMPLE = 4

INTRO_CANVAS = (202, 143)
INTRO_BIRD_RECT = (84.0, 6.0, 112.0, 131.0)   # x, y, w, h in 1x canvas units
# Two tapered motion trails behind the bird: (tip, base centre, base width).
INTRO_TRAILS = (
    ((8.0, 120.0), (96.0, 82.0), 7.0),
    ((46.0, 139.0), (112.0, 112.0), 6.0),
)


# ---------------------------------------------------------------- master

def load_parts(path):
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if im is None:
        sys.exit(f"cannot read master: {path}")
    if im.shape[0] != 1024 or im.shape[1] != 1024:
        sys.exit(f"master must be 1024x1024, got {im.shape[1]}x{im.shape[0]}")
    bgr = im[:, :, :3]
    hard = (bgr.min(axis=2) > 200).astype(np.uint8)
    n, labels, stats, _ = cv2.connectedComponentsWithStats(hard, 8)

    comps = [(i, *stats[i]) for i in range(1, n) if stats[i][4] >= 500]
    rings = [c for c in comps if c[3] > 600]
    rest = sorted((c for c in comps if c[3] <= 600), key=lambda c: -c[5])
    if len(rings) != 1 or len(rest) != 3:
        sys.exit("unexpected master layout: want 1 ring + 3 glyph parts, got "
                 f"{len(rings)} + {len(rest)}")

    # Soft coverage from the red channel: the blue background and its shadow
    # have red near 0, the white artwork 255. Keeps antialiased edges.
    coverage = np.clip((bgr[:, :, 2].astype(np.float32) / 255 - 0.1) / 0.9,
                       0, 1)
    kernel = np.ones((5, 5), np.uint8)
    parts = {}
    for name, comp in zip(("body", "wing", "envelope"), rest):
        region = cv2.dilate((labels == comp[0]).astype(np.uint8), kernel, 2)
        parts[name] = coverage * region

    xs0 = min(c[1] for c in rest)
    ys0 = min(c[2] for c in rest)
    xs1 = max(c[1] + c[3] for c in rest)
    ys1 = max(c[2] + c[4] for c in rest)
    box = (xs0 - 2, ys0 - 2, xs1 - xs0 + 4, ys1 - ys0 + 4)
    return parts, box


# ---------------------------------------------------------------- raster

def place(box, rect):
    """Scale and offset fitting master box into rect, centred."""
    bx, by, bw, bh = box
    rx, ry, rw, rh = rect
    s = min(rw / bw, rh / bh)
    ox = rx + (rw - bw * s) / 2 - bx * s
    oy = ry + (rh - bh * s) / 2 - by * s
    return s, ox, oy


def render(mask, size, box, rect):
    """Render a master-space mask into a size canvas, rect in canvas px."""
    w, h = size
    s, ox, oy = place(box, rect)
    k = SUPERSAMPLE
    m = np.float32([[s * k, 0, ox * k], [0, s * k, oy * k]])
    big = cv2.warpAffine(mask, m, (w * k, h * k), flags=cv2.INTER_AREA
                         if s * k < 1 else cv2.INTER_LINEAR)
    return cv2.resize(big, (w, h), interpolation=cv2.INTER_AREA)


def trail_layer(size, scale):
    w, h = size
    k = SUPERSAMPLE
    big = np.zeros((h * k, w * k), np.float32)
    for (tx, ty), (bx, by), bw in INTRO_TRAILS:
        dx, dy = bx - tx, by - ty
        ln = (dx * dx + dy * dy) ** 0.5
        nx, ny = -dy / ln, dx / ln
        pts = [(tx, ty),
               (bx + nx * bw / 2, by + ny * bw / 2),
               (bx - nx * bw / 2, by - ny * bw / 2)]
        poly = np.array([[x * scale * k, y * scale * k] for x, y in pts],
                        np.int32)
        cv2.fillPoly(big, [poly], 1.0, lineType=cv2.LINE_AA)
    return cv2.resize(big, (w, h), interpolation=cv2.INTER_AREA)


def save_mask_png(arr, path):
    v = (np.clip(arr, 0, 1) * 255).round().astype(np.uint8)
    rgba = np.dstack([v, v, v, np.full_like(v, 255)])
    Image.fromarray(rgba, "RGBA").save(path, optimize=True)


def suffix(scale):
    return "" if scale == 1 else f"@{scale}x"


# ---------------------------------------------------------------- vector

def contours_of(mask):
    hard = (mask > 0.5).astype(np.uint8)
    found, _ = cv2.findContours(hard, cv2.RETR_CCOMP,
                                cv2.CHAIN_APPROX_NONE)
    return [cv2.approxPolyDP(c, 1.0, True).reshape(-1, 2)
            for c in found if len(c) >= 3]


def path_data(contours, s, ox, oy):
    out = []
    for c in contours:
        pts = [f"{x * s + ox:.3f},{y * s + oy:.3f}" for x, y in c]
        out.append("M" + " L".join(pts) + " Z")
    return " ".join(out)


def rasterize(contours, s, ox, oy, size, px):
    """Even-odd fill of the transformed contours at px pixels per unit."""
    img = np.zeros((int(size * px), int(size * px)), np.uint8)
    polys = [np.array([[(x * s + ox) * px, (y * s + oy) * px]
                       for x, y in c], np.int32) for c in contours]
    cv2.fillPoly(img, polys, 255)
    return img


def fit_tray(contours, box):
    """Top-right anchored fit that keeps the unread-dot corner empty."""
    bx, by, bw, bh = box
    margin = 0.6
    cx, cy, r = TRAY_DOT
    r += TRAY_DOT_CLEARANCE
    px = 20
    yy, xx = np.mgrid[0:16 * px, 0:16 * px]
    dot = ((xx + 0.5) / px - cx) ** 2 + ((yy + 0.5) / px - cy) ** 2 <= r * r
    s = (16 - 2 * margin) / max(bw, bh)
    for _ in range(30):
        ox = 16 - margin - (bx + bw) * s
        oy = margin + (16 - 2 * margin - bh * s) / 2 - by * s
        if not (rasterize(contours, s, ox, oy, 16, px)[dot] > 0).any():
            return s, ox, oy
        s *= 0.96
    sys.exit("tray glyph cannot clear the unread dot area")


SVG_HEAD = ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<svg width="{w}px" height="{w}px" viewBox="0 0 {w} {w}" '
            'version="1.1" xmlns="http://www.w3.org/2000/svg">\n')
SVG_GLYPH = ('    <path d="{d}" fill="#FFFFFF" fill-rule="evenodd" '
             'stroke="none"/>\n')


def write_svg(path, width, d, extra=""):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(SVG_HEAD.format(w=width))
        f.write(SVG_GLYPH.format(d=d))
        f.write(extra)
        f.write("</svg>\n")


# ---------------------------------------------------------------- preview

def preview(out_dir, parts, box, tray):
    os.makedirs(out_dir, exist_ok=True)
    contours, s, ox, oy = tray
    tiles = []
    for size in (16, 20, 24, 32):
        for dark in (False, True):
            for dot in (None, (0xf2, 0x3c, 0x34), (0x88, 0x88, 0x88)):
                k = 8
                cov = rasterize(contours, s * size / 16, ox * size / 16,
                                oy * size / 16, size, k).astype(np.float32)
                cov = cv2.resize(cov / 255, (size, size),
                                 interpolation=cv2.INTER_AREA)
                bg = np.full((size, size, 3), 0x20 if dark else 0xf3,
                             np.float32)
                fg = 255.0 if dark else 0.0
                a = cov * (1.0 if dark else 228 / 255)
                tile = bg * (1 - a[..., None]) + fg * a[..., None]
                if dot:
                    yy, xx = np.mgrid[0:size, 0:size]
                    cx, cy, r = (v * size / 16 for v in TRAY_DOT)
                    inside = ((xx + 0.5 - cx) ** 2 + (yy + 0.5 - cy) ** 2
                              <= r * r)
                    tile[inside] = dot
                tile = cv2.resize(tile, (128, 128),
                                  interpolation=cv2.INTER_NEAREST)
                tiles.append(np.pad(tile, ((4, 4), (4, 4), (0, 0)),
                                    constant_values=128))
    rows = [np.hstack(tiles[i:i + 6]) for i in range(0, len(tiles), 6)]
    tray_sheet = np.vstack(rows)

    themes = {
        "night": ("6e5cfe", "4f3ed6", "38a885", "d8d7e2", "a7a4b5", "ffffff"),
        "day": ("6e5cfe", "4f3ed6", "5effcc", "d8d5e8", "bcb8d4", "ffffff"),
    }
    covers = []
    layers = intro_layers(parts, box, 3)
    for name, (top, bottom, *cols) in themes.items():
        w, h = INTRO_CANVAS[0] * 3, INTRO_CANVAS[1] * 3
        t = np.linspace(0, 1, h)[:, None, None]
        c0 = np.array([int(top[i:i + 2], 16) for i in (4, 2, 0)], np.float32)
        c1 = np.array([int(bottom[i:i + 2], 16) for i in (4, 2, 0)],
                      np.float32)
        img = np.broadcast_to(c0 * (1 - t) + c1 * t, (h, w, 3)).copy()
        for layer, col in zip(("trace", "inner", "outer", "top"), cols):
            c = np.array([int(col[i:i + 2], 16) for i in (4, 2, 0)],
                         np.float32)
            a = layers[layer][..., None]
            img = img * (1 - a) + c * a
        covers.append(img)
    cover_sheet = np.hstack(covers)

    width = max(tray_sheet.shape[1], cover_sheet.shape[1])
    pad = lambda im: np.pad(im, ((0, 0), (0, width - im.shape[1]), (0, 0)),
                            constant_values=40)
    sheet = np.vstack([pad(tray_sheet), pad(cover_sheet)])
    path = os.path.join(out_dir, "glyph-preview.png")
    cv2.imwrite(path, np.clip(sheet, 0, 255).astype(np.uint8))
    return path


# ---------------------------------------------------------------- main

def intro_layers(parts, box, scale):
    size = (INTRO_CANVAS[0] * scale, INTRO_CANVAS[1] * scale)
    rect = tuple(v * scale for v in INTRO_BIRD_RECT)
    return {
        "top": render(parts["body"], size, box, rect),
        "outer": render(parts["wing"], size, box, rect),
        "inner": render(parts["envelope"], size, box, rect),
        "trace": trail_layer(size, scale),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--master", default=DEFAULT_MASTER)
    ap.add_argument("--preview", help="also write a preview sheet here")
    args = ap.parse_args()

    parts, box = load_parts(args.master)
    bird = parts["body"] + parts["wing"]
    full = np.clip(bird + parts["envelope"], 0, 1)
    written = []

    for scale in (1, 2, 3):
        for name, layer in intro_layers(parts, box, scale).items():
            p = os.path.join(ICONS, f"intro_plane_{name}{suffix(scale)}.png")
            save_mask_png(layer, p)
            written.append(p)

        n = 35 * scale
        inset = n * 0.19
        p = os.path.join(ICONS, f"intro_qr_plane{suffix(scale)}.png")
        save_mask_png(render(full, (n, n), box,
                             (inset, inset, n - 2 * inset, n - 2 * inset)), p)
        written.append(p)

        n = 22 * scale
        inset = n * 0.07
        p = os.path.join(ICONS, f"mac_tray_icon{suffix(scale)}.png")
        save_mask_png(render(bird, (n, n), box,
                             (inset, inset, n - 2 * inset, n - 2 * inset)), p)
        written.append(p)

    full_contours = contours_of(full)
    s, ox, oy = place(box, (250.0, 250.0, 500.0, 500.0))
    p = os.path.join(ICONS, "plane_white.svg")
    write_svg(p, 1000, path_data(full_contours, s, ox, oy))
    written.append(p)

    bird_contours = contours_of(bird)
    s, ox, oy = fit_tray(bird_contours, box)
    d = path_data(bird_contours, s, ox, oy)
    cx, cy, r = TRAY_DOT
    dots = {
        "tray_monochrome.svg": "",
        "tray_monochrome_attention.svg":
            f'    <circle class="error" fill="#f23c34" cx="{cx}" cy="{cy}" '
            f'r="{r}"/>\n',
        "tray_monochrome_mute.svg":
            f'    <circle fill="#888888" cx="{cx}" cy="{cy}" r="{r}"/>\n',
    }
    for name, extra in dots.items():
        p = os.path.join(ICONS, name)
        write_svg(p, 16, d, extra)
        written.append(p)

    print(f"master box {box}, tray scale {s:.5f}, "
          f"{len(written)} files written")
    if args.preview:
        print("preview:", preview(args.preview, parts, box,
                                  (bird_contours, s, ox, oy)))


if __name__ == "__main__":
    main()
