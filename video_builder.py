"""Studio-grade 1920x1080 (16:9) motion-graphics video & 1280x720 thumbnail builder."""

from __future__ import annotations

import asyncio
import os
import random
import subprocess
import tempfile
import textwrap
import time
from functools import lru_cache
from pathlib import Path
from typing import List, Tuple

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from checkout_demo import build_checkout_demo_static_bg, render_checkout_demo_frame
from scripts_bank import LongVideoScript, Slide, Theme, get_coupon_code, get_website

WIDTH = 1920
HEIGHT = 1080
THUMB_W = 1280
THUMB_H = 720
FPS = 30
XFADE_SEC = 0.40
ANIM_IN_SEC = 2.0

ROOT_DIR = Path(__file__).resolve().parent
ASSETS_DIR = ROOT_DIR / "assets"
FONTS_DIR = ASSETS_DIR / "fonts"
AUDIO_DIR = ASSETS_DIR / "audio"

BUNDLED_DISPLAY_FONT = FONTS_DIR / "PlusJakartaSans-Bold.ttf"
BUNDLED_BODY_FONT = FONTS_DIR / "NotoSans-Regular.ttf"
BUNDLED_MONO_FONT = FONTS_DIR / "JetBrainsMono-Bold.ttf"

FONT_BOLD_CANDIDATES = [
    str(BUNDLED_DISPLAY_FONT),
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]

FONT_REG_CANDIDATES = [
    str(BUNDLED_BODY_FONT),
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "C:/Windows/Fonts/arial.ttf",
]

FONT_MONO_CANDIDATES = [
    str(BUNDLED_MONO_FONT),
    str(BUNDLED_DISPLAY_FONT),
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "C:/Windows/Fonts/consolab.ttf",
]


@lru_cache(maxsize=256)
def _load_font(
    size: int,
    bold: bool = False,
    body: bool = False,
    mono: bool = False,
) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    if mono:
        candidates = FONT_MONO_CANDIDATES
    elif body and not bold:
        candidates = FONT_REG_CANDIDATES
    elif body and bold:
        candidates = [str(BUNDLED_BODY_FONT)] + FONT_BOLD_CANDIDATES
    else:
        candidates = FONT_BOLD_CANDIDATES if bold else FONT_REG_CANDIDATES

    for path in candidates:
        if os.path.exists(path):
            font = ImageFont.truetype(path, size)
            try:
                axes = font.get_variation_axes()
                if axes:
                    weight = 800 if (bold and mono) else (700 if bold else 500)
                    vals = []
                    for ax in axes:
                        name = ax.get("name", b"").decode(errors="ignore").lower()
                        if "weight" in name:
                            vals.append(max(ax["minimum"], min(ax["maximum"], weight)))
                        else:
                            vals.append(ax.get("default", ax["maximum"]))
                    font.set_variation_by_axes(vals)
            except Exception:
                pass
            return font
    return ImageFont.load_default()


def _clamp01(x: float) -> float:
    return max(0.0, min(1.0, x))


def _ease_out(t: float) -> float:
    t = _clamp01(t)
    return 1.0 - (1.0 - t) ** 3


def _vertical_gradient(w: int, h: int, top: tuple[int, int, int], bottom: tuple[int, int, int]) -> Image.Image:
    img = Image.new("RGB", (w, h), top)
    draw = ImageDraw.Draw(img)
    for y in range(h):
        ratio = y / max(h - 1, 1)
        r = int(top[0] + (bottom[0] - top[0]) * ratio)
        g = int(top[1] + (bottom[1] - top[1]) * ratio)
        b = int(top[2] + (bottom[2] - top[2]) * ratio)
        draw.line([(0, y), (w, y)], fill=(r, g, b))
    return img


def _blend(base: tuple[int, int, int], overlay: tuple[int, int, int], alpha: float) -> tuple[int, int, int]:
    a = _clamp01(alpha)
    return tuple(int(base[i] * (1 - a) + overlay[i] * a) for i in range(3))


def _clean_display_site(website: str) -> str:
    """Strip scheme and trailing slash for clean visual rendering on slides/thumbnails."""
    cleaned = website.strip()
    for prefix in ("https://", "http://"):
        if cleaned.lower().startswith(prefix):
            cleaned = cleaned[len(prefix) :]
            break
    return cleaned.rstrip("/")


def _site_host(website: str) -> str:
    return _clean_display_site(website).split("/")[0]


def _fit_font(
    draw: ImageDraw.ImageDraw,
    text: str,
    max_width: int,
    max_size: int,
    min_size: int = 20,
    bold: bool = True,
    body: bool = False,
    mono: bool = False,
) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    size = max_size
    while size >= min_size:
        font = _load_font(size, bold=bold, body=body, mono=mono)
        bb = draw.textbbox((0, 0), text, font=font)
        if (bb[2] - bb[0]) <= max_width:
            return font
        size -= 3
    return _load_font(min_size, bold=bold, body=body, mono=mono)


def _add_soft_shadow(
    canvas: Image.Image,
    box: list[int],
    radius: int,
    blur: int = 16,
    alpha: int = 110,
    offset: tuple[int, int] = (0, 10),
) -> Image.Image:
    pad = blur * 2 + 8
    lx0 = max(0, box[0] + min(0, offset[0]) - pad)
    ly0 = max(0, box[1] + min(0, offset[1]) - pad)
    lx1 = min(canvas.width, box[2] + max(0, offset[0]) + pad)
    ly1 = min(canvas.height, box[3] + max(0, offset[1]) + pad)
    if lx1 <= lx0 or ly1 <= ly0:
        return canvas

    patch = canvas.crop((lx0, ly0, lx1, ly1)).convert("RGBA")
    shadow = Image.new("RGBA", patch.size, (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    sdraw.rounded_rectangle(
        [
            box[0] + offset[0] - lx0,
            box[1] + offset[1] - ly0,
            box[2] + offset[0] - lx0,
            box[3] + offset[1] - ly0,
        ],
        radius=radius,
        fill=(0, 0, 0, alpha),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(blur))
    patch = Image.alpha_composite(patch, shadow).convert("RGB")
    canvas.paste(patch, (lx0, ly0))
    return canvas


def _draw_tech_grid(draw: ImageDraw.ImageDraw, w: int, h: int, theme: Theme, step: int = 72) -> None:
    line_col = _blend(theme.bg_top, theme.accent, 0.06)
    for x in range(0, w, step):
        draw.line([(x, 0), (x, h)], fill=line_col, width=1)
    for y in range(0, h, step):
        draw.line([(0, y), (w, y)], fill=line_col, width=1)


def _build_base_canvas(
    theme: Theme,
    slide_index: int,
    total_slides: int,
    coupon_code: str,
    display_site: str,
    site_host: str,
) -> Image.Image:
    """Pre-render the common layered background, grid, header, and footer once per slide."""
    img = _vertical_gradient(WIDTH, HEIGHT, theme.bg_top, theme.bg_bottom)
    draw = ImageDraw.Draw(img)

    _draw_tech_grid(draw, WIDTH, HEIGHT, theme)

    # Soft radial corner glows
    glow_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow_layer)
    gdraw.ellipse([WIDTH - 540, -240, WIDTH + 260, 560], fill=(*theme.accent, 34))
    gdraw.ellipse([-300, HEIGHT - 420, 340, HEIGHT + 220], fill=(*theme.accent, 26))
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(65))
    img = Image.alpha_composite(img.convert("RGBA"), glow_layer).convert("RGB")
    draw = ImageDraw.Draw(img)

    # Top header bar
    draw.rectangle([0, 0, WIDTH, 92], fill=_blend(theme.bg_top, (0, 0, 0), 0.30))
    font_nav = _load_font(25, bold=True)
    draw.text(
        (64, 46),
        f"MATHONGO QUIZRR  •  {site_host.upper()}",
        font=font_nav,
        fill=theme.text_secondary,
        anchor="lm",
    )
    draw.text(
        (WIDTH - 64, 46),
        f"SECTION {slide_index + 1} / {total_slides}",
        font=font_nav,
        fill=theme.accent,
        anchor="rm",
    )

    # Subtle bottom footer bar
    font_foot = _load_font(22, bold=False, body=True)
    draw.text(
        (WIDTH // 2, HEIGHT - 32),
        f"MathonGo Quizrr Coupon: {coupon_code}  •  Extra ₹1,000 Off  •  Link: {display_site}",
        font=font_foot,
        fill=theme.text_secondary,
        anchor="mm",
    )
    return img


def _draw_standard_sidebar(
    img: Image.Image,
    theme: Theme,
    coupon_code: str,
    display_site: str,
) -> Image.Image:
    """Draw the persistent right-hand coupon & website sidebar onto a canvas."""
    side_x0, side_x1 = 1330, WIDTH - 70
    side_box = [side_x0, 150, side_x1, 958]
    img = _add_soft_shadow(img, side_box, radius=30, blur=20, alpha=125)
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle(side_box, radius=30, fill=theme.panel_bg, outline=theme.accent, width=3)
    side_cx = (side_x0 + side_x1) // 2

    draw.text((side_cx, 212), "OFFICIAL DISCOUNT CODE", font=_load_font(23, bold=True), fill=theme.accent, anchor="mm")
    draw.text((side_cx, 270), "MathonGo Quizrr", font=_load_font(38, bold=True), fill=theme.text_primary, anchor="mm")
    draw.text((side_cx, 316), "Test Series 2026-27", font=_load_font(29, bold=True), fill=theme.text_secondary, anchor="mm")

    code_card = [side_x0 + 24, 364, side_x1 - 24, 624]
    draw.rounded_rectangle(code_card, radius=26, fill=theme.accent, outline=theme.text_primary, width=4)
    draw.text((side_cx, 412), "USE COUPON CODE", font=_load_font(25, bold=True), fill=theme.accent_text, anchor="mm")
    draw.text(
        (side_cx, 520),
        coupon_code,
        font=_fit_font(draw, coupon_code, 430, 118, min_size=48, bold=True, mono=True),
        fill=theme.accent_text,
        anchor="mm",
    )

    draw.rounded_rectangle(
        [side_x0 + 24, 654, side_x1 - 24, 784],
        radius=22,
        fill=theme.card_bg,
        outline=_blend(theme.accent, (255, 255, 255), 0.25),
        width=2,
    )
    draw.text((side_cx, 690), "LINK IN DESCRIPTION", font=_load_font(21, bold=True), fill=theme.text_secondary, anchor="mm")
    draw.text(
        (side_cx, 742),
        display_site,
        font=_fit_font(draw, display_site, 424, 34, min_size=17, bold=True),
        fill=theme.accent,
        anchor="mm",
    )

    note_lines = textwrap.wrap(
        "Remove QZRPASS2027 & apply at checkout for extra ₹1,000 off.",
        width=28,
    )
    ny = 824
    font_side_body = _load_font(25, bold=False, body=True)
    for line in note_lines:
        draw.text((side_cx, ny), line, font=font_side_body, fill=theme.text_secondary, anchor="mm")
        ny += 36
    return img


def _render_standard_slide_image(
    base_bg: Image.Image,
    slide: Slide,
    theme: Theme,
    slide_index: int,
    total_slides: int,
    coupon_code: str,
    display_site: str,
    t_anim: float = 1.0,
    t_prog: float = 1.0,
    sidebar_baked: bool = False,
) -> Image.Image:
    """Render a frame of a title/content/cta slide with smooth entrance easing."""
    img = base_bg.copy()

    # Smooth progress bar along top
    draw = ImageDraw.Draw(img)
    p0 = slide_index / total_slides
    p1 = (slide_index + 1) / total_slides
    progress_w = int(WIDTH * (p0 + (p1 - p0) * _clamp01(t_prog)))
    draw.rectangle([0, 92, WIDTH, 100], fill=_blend(theme.panel_bg, (255, 255, 255), 0.10))
    draw.rectangle([0, 92, progress_w, 100], fill=theme.accent)

    if slide.layout == "cta":
        e_card = _ease_out(_clamp01(t_anim / 0.55))
        e_code = _ease_out(_clamp01((t_anim - 0.15) / 0.55))
        e_link = _ease_out(_clamp01((t_anim - 0.35) / 0.55))

        font_badge = _load_font(28, bold=True)
        badge_txt = slide.badge.upper()
        bb = draw.textbbox((0, 0), badge_txt, font=font_badge)
        bw, bh = (bb[2] - bb[0]) + 60, (bb[3] - bb[1]) + 28
        bx0 = (WIDTH - bw) // 2
        by_off = int((1.0 - e_card) * 28)
        draw.rounded_rectangle([bx0, 140 + by_off, bx0 + bw, 140 + by_off + bh], radius=bh // 2, fill=theme.accent)
        draw.text((WIDTH // 2, 140 + by_off + bh // 2), badge_txt, font=font_badge, fill=theme.accent_text, anchor="mm")

        panel_box = [160, 232 + by_off, WIDTH - 160, 918 + by_off]
        img = _add_soft_shadow(img, panel_box, radius=36, blur=20, alpha=125)
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle(panel_box, radius=36, fill=theme.panel_bg, outline=theme.accent, width=4)

        if e_code > 0.05:
            dy_c = int((1.0 - e_code) * 24)
            draw.text(
                (WIDTH // 2, 296 + by_off + dy_c),
                "APPLY VERIFIED MATHONGO COUPON CODE",
                font=_load_font(32, bold=True),
                fill=theme.text_secondary,
                anchor="mm",
            )
            code_box = [250, 344 + by_off + dy_c, WIDTH - 250, 588 + by_off + dy_c]
            img = _add_soft_shadow(img, code_box, radius=30, blur=18, alpha=105)
            draw = ImageDraw.Draw(img)
            draw.rounded_rectangle(code_box, radius=30, fill=theme.accent, outline=theme.text_primary, width=5)
            draw.text(
                (WIDTH // 2, 466 + by_off + dy_c),
                coupon_code,
                font=_fit_font(draw, coupon_code, 1280, 174, min_size=64, bold=True, mono=True),
                fill=theme.accent_text,
                anchor="mm",
            )

        if e_link > 0.05:
            dy_l = int((1.0 - e_link) * 20)
            draw.rounded_rectangle(
                [250, 616 + by_off + dy_l, WIDTH - 250, 712 + by_off + dy_l],
                radius=22,
                fill=theme.card_bg,
                outline=theme.accent,
                width=3,
            )
            cta_link_txt = f"Link in Description: {display_site}"
            draw.text(
                (WIDTH // 2, 664 + by_off + dy_l),
                cta_link_txt,
                font=_fit_font(draw, cta_link_txt, 1340, 38, min_size=20, bold=True),
                fill=theme.text_primary,
                anchor="mm",
            )
            font_sub = _load_font(31, bold=False, body=True)
            y_b = 764 + by_off + dy_l
            for item in slide.bullets[:2]:
                for line in textwrap.wrap(item, width=68):
                    draw.text((WIDTH // 2, y_b), line, font=font_sub, fill=theme.text_secondary, anchor="mm")
                    y_b += 46
                y_b += 6
        return img

    left_x0, left_x1 = 70, 1280
    if not sidebar_baked:
        img = _draw_standard_sidebar(img, theme, coupon_code, display_site)
        draw = ImageDraw.Draw(img)

    # Left column animated elements
    e_head = _ease_out(_clamp01(t_anim / 0.35))
    head_y_off = int((1.0 - e_head) * 26)
    if e_head > 0.02:
        font_badge = _load_font(25, bold=True)
        badge_txt = slide.badge.upper()
        bb = draw.textbbox((0, 0), badge_txt, font=font_badge)
        bw, bh = (bb[2] - bb[0]) + 48, (bb[3] - bb[1]) + 24
        draw.rounded_rectangle([left_x0, 152 + head_y_off, left_x0 + bw, 152 + head_y_off + bh], radius=bh // 2, fill=theme.accent)
        draw.text((left_x0 + bw // 2, 152 + head_y_off + bh // 2), badge_txt, font=font_badge, fill=theme.accent_text, anchor="mm")

        font_h1 = _load_font(60 if slide.layout == "title" else 54, bold=True)
        h_lines = textwrap.wrap(slide.headline, width=30)
        y_cur = 250 + head_y_off
        for line in h_lines:
            draw.text((left_x0, y_cur), line, font=font_h1, fill=theme.text_primary, anchor="lt")
            y_cur += 72

        # Expanding accent bar
        e_bar = _ease_out(_clamp01((t_anim - 0.12) / 0.30))
        bar_w = max(8, int(148 * e_bar))
        y_cur += 14
        draw.rounded_rectangle([left_x0, y_cur, left_x0 + bar_w, y_cur + 8], radius=4, fill=theme.accent)
        y_cur_base = y_cur + 44
    else:
        h_lines = textwrap.wrap(slide.headline, width=30)
        y_cur_base = 250 + len(h_lines) * 72 + 58

    # Staggered animated bullet cards
    font_bullet = _load_font(31, bold=False, body=True)
    font_num = _load_font(28, bold=True)
    y_cur = y_cur_base
    for idx, bullet in enumerate(slide.bullets):
        wrapped = textwrap.wrap(bullet, width=54)
        card_h = max(110, 40 + len(wrapped) * 43)

        t_card = _clamp01((t_anim - (0.20 + idx * 0.20)) / 0.35)
        e_card = _ease_out(t_card)
        if e_card > 0.02:
            x_shift = int((1.0 - e_card) * -42)
            y_shift = int((1.0 - e_card) * 14)
            card_box = [left_x0 + x_shift, y_cur + y_shift, left_x1 + x_shift, y_cur + card_h + y_shift]
            img = _add_soft_shadow(img, card_box, radius=22, blur=12, alpha=int(80 * e_card), offset=(0, 8))
            draw = ImageDraw.Draw(img)
            draw.rounded_rectangle(
                card_box,
                radius=22,
                fill=_blend(theme.bg_bottom, theme.card_bg, e_card),
                outline=_blend(theme.card_bg, (255, 255, 255), 0.16),
                width=2,
            )

            cx, cy = card_box[0] + 48, card_box[1] + card_h // 2
            draw.ellipse([cx - 24, cy - 24, cx + 24, cy + 24], fill=theme.accent)
            draw.text((cx, cy), str(idx + 1), font=font_num, fill=theme.accent_text, anchor="mm")

            text_block_h = len(wrapped) * 43
            ty = card_box[1] + (card_h - text_block_h) // 2 + 2
            for line in wrapped:
                draw.text((card_box[0] + 96, ty), line, font=font_bullet, fill=theme.text_primary, anchor="lt")
                ty += 43

        y_cur += card_h + 22

    return img


def render_slide_frame(
    slide: Slide,
    theme: Theme,
    slide_index: int,
    total_slides: int,
    coupon_code: str,
    website: str,
    out_png: Path,
) -> Path:
    """Render a single static/preview frame for any slide layout (including checkout_demo)."""
    display_site = _clean_display_site(website)
    site_host = _site_host(website)
    base_bg = _build_base_canvas(theme, slide_index, total_slides, coupon_code, display_site, site_host)

    if slide.layout == "checkout_demo":
        img = render_checkout_demo_frame(
            base_bg=base_bg,
            slide=slide,
            theme=theme,
            coupon_code=coupon_code,
            display_site=display_site,
            site_host=site_host,
            slide_index=slide_index,
            total_slides=total_slides,
            t_norm=0.88,
            load_font=_load_font,
            fit_font=_fit_font,
        )
    else:
        img = _render_standard_slide_image(
            base_bg=base_bg,
            slide=slide,
            theme=theme,
            slide_index=slide_index,
            total_slides=total_slides,
            coupon_code=coupon_code,
            display_site=display_site,
            t_anim=1.0,
            t_prog=1.0,
        )

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png, format="PNG")
    return out_png


def render_thumbnail(
    script: LongVideoScript,
    theme: Theme,
    coupon_code: str,
    website: str,
    out_png: Path,
) -> Path:
    display_site = _clean_display_site(website)
    img = _vertical_gradient(THUMB_W, THUMB_H, theme.bg_top, theme.bg_bottom)
    draw = ImageDraw.Draw(img)
    _draw_tech_grid(draw, THUMB_W, THUMB_H, theme, step=64)
    style = getattr(script, "creative_style", "hero_center")

    if style == "split_badge":
        draw.ellipse([-140, -140, 420, 420], fill=_blend(theme.bg_top, theme.accent, 0.16))
        draw.rectangle([0, 0, THUMB_W, 114], fill=_blend(theme.bg_top, (0, 0, 0), 0.3))
        draw.rectangle([0, 110, THUMB_W, 118], fill=theme.accent)
        top_txt = f"MATHONGO QUIZRR COUPON CODE  •  {script.thumb_top}"
        draw.text(
            (THUMB_W // 2, 56),
            top_txt,
            font=_fit_font(draw, top_txt, THUMB_W - 80, 34),
            fill=theme.text_primary,
            anchor="mm",
        )

        code_box = [72, 148, THUMB_W - 72, 444]
        img = _add_soft_shadow(img, code_box, radius=32, blur=18, alpha=125)
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle(code_box, radius=32, fill=theme.accent, outline=theme.text_primary, width=6)
        draw.text((THUMB_W // 2, 198), "USE MATHONGO COUPON CODE", font=_load_font(30, bold=True), fill=theme.accent_text, anchor="mm")
        draw.text(
            (THUMB_W // 2, 326),
            coupon_code,
            font=_fit_font(draw, coupon_code, 1040, 196, bold=True, mono=True),
            fill=theme.accent_text,
            anchor="mm",
        )

        draw.rounded_rectangle([72, 474, 512, 608], radius=24, fill=theme.panel_bg, outline=theme.accent, width=4)
        draw.text((292, 518), "VERIFIED 2027 OFFER", font=_load_font(22, bold=True), fill=theme.accent, anchor="mm")
        draw.text((292, 568), "EXTRA ₹1,000 OFF", font=_load_font(40, bold=True, body=True), fill=theme.text_primary, anchor="mm")

        draw.rounded_rectangle([540, 474, THUMB_W - 72, 608], radius=24, fill=theme.card_bg, outline=theme.accent, width=4)
        rcx = (540 + THUMB_W - 72) // 2
        draw.text((rcx, 518), "DIRECT OFFER LINK IN DESCRIPTION", font=_load_font(22, bold=True), fill=theme.text_secondary, anchor="mm")
        draw.text((rcx, 568), display_site, font=_fit_font(draw, display_site, 610, 40, min_size=18), fill=theme.accent, anchor="mm")

        bottom_line = f"MathonGo Quizrr Test Series  •  {script.thumb_main}"
        draw.text(
            (THUMB_W // 2, 666),
            bottom_line,
            font=_fit_font(draw, bottom_line, THUMB_W - 120, 32, min_size=20),
            fill=theme.text_secondary,
            anchor="mm",
        )

    elif style == "diagonal_card":
        draw.polygon([(0, 420), (THUMB_W, 180), (THUMB_W, THUMB_H), (0, THUMB_H)], fill=_blend(theme.bg_bottom, theme.accent, 0.14))
        draw.rounded_rectangle([28, 28, THUMB_W - 28, THUMB_H - 28], radius=26, outline=theme.accent, width=5)

        draw.rounded_rectangle([60, 52, 760, 120], radius=22, fill=theme.card_bg, outline=theme.accent, width=3)
        draw.text((410, 86), script.thumb_top, font=_fit_font(draw, script.thumb_top, 640, 32), fill=theme.text_primary, anchor="mm")
        draw.rounded_rectangle([786, 52, THUMB_W - 60, 120], radius=22, fill=theme.accent)
        draw.text((1003, 86), "EXTRA ₹1,000 OFF", font=_load_font(34, bold=True, body=True), fill=theme.accent_text, anchor="mm")

        draw.text(
            (THUMB_W // 2, 166),
            "MATHONGO QUIZRR COUPON CODE",
            font=_fit_font(draw, "MATHONGO QUIZRR COUPON CODE", THUMB_W - 120, 42),
            fill=theme.accent,
            anchor="mm",
        )

        draw.rounded_rectangle([92, 218, THUMB_W - 68, 504], radius=34, fill=_blend(theme.bg_top, (0, 0, 0), 0.5))
        draw.rounded_rectangle([72, 200, THUMB_W - 88, 486], radius=34, fill=theme.accent, outline=theme.text_primary, width=6)
        draw.text(
            (THUMB_W // 2 - 8, 344),
            coupon_code,
            font=_fit_font(draw, coupon_code, 1020, 198, bold=True, mono=True),
            fill=theme.accent_text,
            anchor="mm",
        )

        draw.rounded_rectangle([72, 530, THUMB_W - 88, 648], radius=22, fill=theme.panel_bg, outline=theme.accent, width=3)
        bottom_txt = f"MAX DISCOUNT  |  {display_site}  |  {script.thumb_main}"
        draw.text(
            (THUMB_W // 2 - 8, 589),
            bottom_txt,
            font=_fit_font(draw, bottom_txt, 1040, 38, min_size=18),
            fill=theme.text_primary,
            anchor="mm",
        )

    elif style == "ribbon_top":
        draw.rectangle([0, 0, THUMB_W, 138], fill=theme.accent)
        draw.text(
            (THUMB_W // 2, 50),
            "EXTRA ₹1,000 OFF  •  MATHONGO COUPON CODE",
            font=_fit_font(draw, "EXTRA ₹1,000 OFF  •  MATHONGO COUPON CODE", THUMB_W - 80, 42, bold=True, body=True),
            fill=theme.accent_text,
            anchor="mm",
        )
        draw.text(
            (THUMB_W // 2, 102),
            script.thumb_top,
            font=_fit_font(draw, script.thumb_top, THUMB_W - 120, 30),
            fill=theme.accent_text,
            anchor="mm",
        )

        draw.rounded_rectangle([56, 164, THUMB_W - 56, 558], radius=32, fill=theme.panel_bg, outline=theme.accent, width=4)
        draw.text(
            (THUMB_W // 2, 206),
            "APPLY COUPON CODE AT CHECKOUT",
            font=_load_font(28, bold=True),
            fill=theme.text_secondary,
            anchor="mm",
        )
        code_box = [92, 240, THUMB_W - 92, 488]
        img = _add_soft_shadow(img, code_box, radius=28, blur=16, alpha=110)
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle(code_box, radius=28, fill=theme.accent, outline=theme.text_primary, width=6)
        draw.text(
            (THUMB_W // 2, 366),
            coupon_code,
            font=_fit_font(draw, coupon_code, 1000, 194, bold=True, mono=True),
            fill=theme.accent_text,
            anchor="mm",
        )
        draw.text(
            (THUMB_W // 2, 524),
            f"{script.thumb_main}  •  VERIFIED 2027 OFFER",
            font=_load_font(28, bold=True),
            fill=theme.accent,
            anchor="mm",
        )

        draw.rounded_rectangle([120, 584, THUMB_W - 120, 676], radius=24, fill=theme.card_bg, outline=theme.accent, width=3)
        site_txt = f"LINK IN DESCRIPTION: {display_site}"
        draw.text(
            (THUMB_W // 2, 630),
            site_txt,
            font=_fit_font(draw, site_txt, 960, 38, min_size=18),
            fill=theme.text_primary,
            anchor="mm",
        )

    else:
        draw.ellipse([THUMB_W - 420, -140, THUMB_W + 140, 420], fill=_blend(theme.bg_top, theme.accent, 0.22))
        draw.ellipse([-160, THUMB_H - 360, 320, THUMB_H + 120], fill=_blend(theme.bg_bottom, theme.accent, 0.14))
        draw.rounded_rectangle([32, 32, THUMB_W - 32, THUMB_H - 32], radius=28, outline=theme.accent, width=6)

        font_top = _load_font(34, bold=True)
        bb = draw.textbbox((0, 0), script.thumb_top, font=font_top)
        bw, bh = (bb[2] - bb[0]) + 64, (bb[3] - bb[1]) + 24
        draw.rounded_rectangle(
            [(THUMB_W - bw) // 2, 60, (THUMB_W + bw) // 2, 60 + bh],
            radius=bh // 2,
            fill=theme.card_bg,
            outline=theme.accent,
            width=3,
        )
        draw.text((THUMB_W // 2, 60 + bh // 2), script.thumb_top, font=font_top, fill=theme.accent, anchor="mm")

        code_box = [76, 140, THUMB_W - 76, 412]
        img = _add_soft_shadow(img, code_box, radius=32, blur=18, alpha=125)
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle(code_box, radius=32, fill=theme.accent, outline=theme.text_primary, width=6)
        draw.text(
            (THUMB_W // 2, 186),
            "USE MATHONGO COUPON CODE",
            font=_load_font(28, bold=True),
            fill=theme.accent_text,
            anchor="mm",
        )
        draw.text(
            (THUMB_W // 2, 306),
            coupon_code,
            font=_fit_font(draw, coupon_code, 1040, 196, bold=True, mono=True),
            fill=theme.accent_text,
            anchor="mm",
        )

        draw.rounded_rectangle(
            [76, 438, THUMB_W - 76, 556],
            radius=24,
            fill=theme.card_bg,
            outline=theme.accent,
            width=4,
        )
        hero_bar_txt = f"EXTRA ₹1,000 OFF  •  {display_site}"
        draw.text(
            (THUMB_W // 2, 497),
            hero_bar_txt,
            font=_fit_font(draw, hero_bar_txt, 1060, 50, min_size=20, bold=True, body=True),
            fill=theme.text_primary,
            anchor="mm",
        )

        draw.text(
            (THUMB_W // 2, 616),
            f"MathonGo Quizrr Best Test Series  •  {script.thumb_main}",
            font=_fit_font(draw, f"MathonGo Quizrr Best Test Series  •  {script.thumb_main}", THUMB_W - 120, 34, min_size=20),
            fill=theme.text_secondary,
            anchor="mm",
        )

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png, format="PNG")
    return out_png


async def _synthesize_edge_tts(text: str, voice: str, rate: str, out_mp3: Path) -> None:
    import edge_tts  # Lazy import so offline --dry-run-silent works without edge-tts

    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate)
    await communicate.save(str(out_mp3))


_EDGE_TTS_DISABLED = False


def _synthesize_tts_with_fallback(text: str, voice: str, rate: str, out_mp3: Path) -> None:
    """Synthesize speech with edge-tts retries, alternate voice fallback, and gTTS safety fallback."""
    global _EDGE_TTS_DISABLED

    fallback_voices = {
        "en-IN-NeerjaNeural": "en-US-JennyNeural",
        "en-IN-PrabhatNeural": "en-US-GuyNeural",
        "en-GB-SoniaNeural": "en-AU-NatashaNeural",
        "en-US-AndrewNeural": "en-AU-WilliamMultilingualNeural",
    }
    candidates = [voice]
    alt = fallback_voices.get(voice, "en-US-AriaNeural")
    if alt != voice:
        candidates.append(alt)

    last_err: Exception | None = None
    if not _EDGE_TTS_DISABLED:
        for c_idx, candidate_voice in enumerate(candidates):
            max_tries = 2 if c_idx == 0 else 1
            for attempt in range(max_tries):
                try:
                    asyncio.run(_synthesize_edge_tts(text, candidate_voice, rate, out_mp3))
                    if out_mp3.exists() and out_mp3.stat().st_size > 0:
                        return
                except Exception as exc:  # noqa: BLE001 - handle transient WS/rate-limit errors from edge-tts
                    last_err = exc
                    wait_sec = (1.5 * (attempt + 1)) + random.uniform(0.2, 0.6)
                    print(
                        f"TTS retry ({candidate_voice}, attempt {attempt + 1}/{max_tries}) after error: "
                        f"{type(exc).__name__}: {exc}"
                    )
                    time.sleep(wait_sec)
        _EDGE_TTS_DISABLED = True

    tld_map = {
        "en-IN-NeerjaNeural": "co.in",
        "en-IN-PrabhatNeural": "com.au",
        "en-GB-SoniaNeural": "co.uk",
        "en-US-AndrewNeural": "com",
    }
    tld = os.getenv("GTTS_TLD", tld_map.get(voice, "com"))
    print(f"Falling back to gTTS (tld={tld}) after edge-tts failure: {last_err}")
    from gtts import gTTS

    gTTS(text=text, lang="en", tld=tld).save(str(out_mp3))


def _generate_silent_audio(duration_sec: float, out_mp3: Path) -> None:
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "lavfi",
            "-i",
            "anullsrc=r=44100:cl=mono",
            "-t",
            f"{duration_sec:.2f}",
            "-q:a",
            "9",
            "-acodec",
            "libmp3lame",
            str(out_mp3),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def _probe_duration(media_path: Path) -> float:
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(media_path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return float(result.stdout.strip())


def _fmt_timestamp(seconds: float) -> str:
    total = int(round(seconds))
    mins, secs = divmod(total, 60)
    return f"{mins}:{secs:02d}"


def _encode_frames_pipe(frames_iter, out_mp4: Path) -> None:
    """Pipe raw RGB24 1920x1080 frames directly to ffmpeg H.264 encoder."""
    proc = subprocess.Popen(
        [
            "ffmpeg",
            "-y",
            "-f",
            "rawvideo",
            "-vcodec",
            "rawvideo",
            "-s",
            f"{WIDTH}x{HEIGHT}",
            "-pix_fmt",
            "rgb24",
            "-r",
            str(FPS),
            "-i",
            "pipe:0",
            "-an",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-r",
            str(FPS),
            "-video_track_timescale",
            "15360",
            str(out_mp4),
        ],
        stdin=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )
    assert proc.stdin is not None
    for frame in frames_iter:
        proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    _, err = proc.communicate()
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg pipe encode failed: {err.decode(errors='replace')}")


def _render_standard_segment(
    base_bg: Image.Image,
    slide: Slide,
    theme: Theme,
    slide_index: int,
    total_slides: int,
    coupon_code: str,
    display_site: str,
    duration_sec: float,
    tmp_dir: Path,
    out_mp4: Path,
) -> None:
    """Render entrance animation (2.0s) + crisp hold tail for standard slides."""
    anim_frames = min(int(round(ANIM_IN_SEC * FPS)), int(round(duration_sec * FPS)))
    render_bg = _draw_standard_sidebar(base_bg.copy(), theme, coupon_code, display_site) if slide.layout != "cta" else base_bg
    baked = slide.layout != "cta"

    def gen_anim():
        for f in range(anim_frames):
            t_anim = f / max(anim_frames - 1, 1)
            t_prog = (f / FPS) / max(duration_sec, 0.1)
            yield _render_standard_slide_image(
                base_bg=render_bg,
                slide=slide,
                theme=theme,
                slide_index=slide_index,
                total_slides=total_slides,
                coupon_code=coupon_code,
                display_site=display_site,
                t_anim=t_anim,
                t_prog=t_prog,
                sidebar_baked=baked,
            )

    hold_sec = max(0.0, duration_sec - (anim_frames / FPS))
    if hold_sec <= 0.05:
        _encode_frames_pipe(gen_anim(), out_mp4)
        return

    anim_mp4 = tmp_dir / f"anim_{slide_index:02d}.mp4"
    hold_png = tmp_dir / f"hold_{slide_index:02d}.png"
    hold_mp4 = tmp_dir / f"hold_{slide_index:02d}.mp4"
    concat_txt = tmp_dir / f"concat_seg_{slide_index:02d}.txt"

    _encode_frames_pipe(gen_anim(), anim_mp4)

    final_frame = _render_standard_slide_image(
        base_bg=render_bg,
        slide=slide,
        theme=theme,
        slide_index=slide_index,
        total_slides=total_slides,
        coupon_code=coupon_code,
        display_site=display_site,
        t_anim=1.0,
        t_prog=1.0,
        sidebar_baked=baked,
    )
    final_frame.save(hold_png, format="PNG")
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loop",
            "1",
            "-framerate",
            str(FPS),
            "-i",
            str(hold_png),
            "-t",
            f"{hold_sec:.3f}",
            "-an",
            "-c:v",
            "libx264",
            "-preset",
            "ultrafast",
            "-crf",
            "14",
            "-pix_fmt",
            "yuv420p",
            "-r",
            str(FPS),
            "-video_track_timescale",
            "15360",
            str(hold_mp4),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    concat_txt.write_text(
        f"file '{anim_mp4.as_posix()}'\nfile '{hold_mp4.as_posix()}'\n",
        encoding="utf-8",
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_txt),
            "-c",
            "copy",
            str(out_mp4),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def _render_checkout_demo_segment(
    base_bg: Image.Image,
    slide: Slide,
    theme: Theme,
    coupon_code: str,
    display_site: str,
    site_host: str,
    slide_index: int,
    total_slides: int,
    duration_sec: float,
    out_mp4: Path,
) -> None:
    """Render full 30fps animated Quizrr checkout demo segment with smart hold caching."""
    total_frames = max(1, int(round(duration_sec * FPS)))
    static_bg = build_checkout_demo_static_bg(
        base_bg=base_bg,
        slide=slide,
        theme=theme,
        coupon_code=coupon_code,
        display_site=display_site,
        load_font=_load_font,
        fit_font=_fit_font,
    )
    hold_cache: dict[str, Image.Image] = {}

    def gen_frames():
        for f in range(total_frames):
            t_norm = f / max(total_frames - 1, 1)
            if t_norm < 0.25:
                cache_key = "state1"
            elif 0.35 <= t_norm < 0.43:
                cache_key = "state2"
            elif t_norm >= 0.84:
                cache_key = "state4"
            else:
                cache_key = ""

            if cache_key and cache_key in hold_cache:
                frame = hold_cache[cache_key].copy()
                draw = ImageDraw.Draw(frame)
                p0 = slide_index / total_slides
                p1 = (slide_index + 1) / total_slides
                prog_w = int(WIDTH * (p0 + (p1 - p0) * _clamp01(t_norm)))
                draw.rectangle([0, 92, WIDTH, 100], fill=_blend(theme.panel_bg, (255, 255, 255), 0.1))
                draw.rectangle([0, 92, prog_w, 100], fill=theme.accent)
                yield frame
            else:
                frame = render_checkout_demo_frame(
                    base_bg=base_bg,
                    slide=slide,
                    theme=theme,
                    coupon_code=coupon_code,
                    display_site=display_site,
                    site_host=site_host,
                    slide_index=slide_index,
                    total_slides=total_slides,
                    t_norm=t_norm,
                    load_font=_load_font,
                    fit_font=_fit_font,
                    static_bg=static_bg,
                )
                if cache_key:
                    hold_cache[cache_key] = frame.copy()
                yield frame

    _encode_frames_pipe(gen_frames(), out_mp4)


def _concat_with_xfade(segment_paths: List[Path], durations: List[float], out_video_mp4: Path) -> None:
    """Join slide video segments using smooth crossfade transitions."""
    if len(segment_paths) == 1:
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(segment_paths[0]), "-c", "copy", str(out_video_mp4)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return

    cmd = ["ffmpeg", "-y"]
    for p in segment_paths:
        cmd.extend(["-i", str(p)])

    filters = []
    cur_label = "[0:v]"
    cumulative = durations[0]
    for i in range(1, len(segment_paths)):
        offset = max(0.0, cumulative - XFADE_SEC)
        out_label = f"[v{i}]" if i < len(segment_paths) - 1 else "[vout]"
        filters.append(f"{cur_label}[{i}:v]xfade=transition=fade:duration={XFADE_SEC:.2f}:offset={offset:.3f}{out_label}")
        cur_label = out_label
        cumulative = offset + durations[i]

    cmd.extend(
        [
            "-filter_complex",
            ";".join(filters),
            "-map",
            "[vout]",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-r",
            str(FPS),
            str(out_video_mp4),
        ]
    )
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def _mix_studio_audio(
    tts_paths: List[Path],
    slide_starts: List[float],
    slide_durations: List[float],
    slide_layouts: List[str],
    coupon_len: int,
    total_dur: float,
    out_audio_m4a: Path,
) -> None:
    """Mix TTS voiceovers, checkout UI SFX, and softly ducked ambient background music."""
    cmd = ["ffmpeg", "-y"]
    input_idx = 0
    filter_parts: List[str] = []
    mix_labels: List[str] = []

    # 1. Voiceover tracks aligned to each slide's post-xfade start + 0.45s lead-in
    for idx, (tts_p, t0) in enumerate(zip(tts_paths, slide_starts)):
        cmd.extend(["-i", str(tts_p)])
        delay_ms = max(0, int(round((t0 + 0.45) * 1000)))
        lbl = f"[vo{idx}]"
        filter_parts.append(
            f"[{input_idx}:a]aresample=44100,aformat=channel_layouts=stereo,adelay={delay_ms}|{delay_ms},volume=1.0{lbl}"
        )
        mix_labels.append(lbl)
        input_idx += 1

    # 2. Checkout demo UI SFX (tap Remove, keystrokes, tap Apply, success chime)
    tap_wav = AUDIO_DIR / "tap.wav"
    key_wav = AUDIO_DIR / "key.wav"
    suc_wav = AUDIO_DIR / "success.wav"

    for t0, dur, layout in zip(slide_starts, slide_durations, slide_layouts):
        if layout != "checkout_demo":
            continue
        sfx_events: List[Tuple[Path, float, float]] = []
        if tap_wav.exists():
            sfx_events.append((tap_wav, t0 + 0.26 * dur, 0.38))
            sfx_events.append((tap_wav, t0 + 0.66 * dur, 0.38))
        if key_wav.exists():
            for k in range(max(1, coupon_len)):
                frac = 0.44 + (0.20 * (k / max(1, coupon_len)))
                sfx_events.append((key_wav, t0 + frac * dur, 0.26))
        if suc_wav.exists():
            sfx_events.append((suc_wav, t0 + 0.74 * dur, 0.34))

        for s_idx, (sfx_path, sfx_t, vol) in enumerate(sfx_events):
            cmd.extend(["-i", str(sfx_path)])
            delay_ms = max(0, int(round(sfx_t * 1000)))
            lbl = f"[sfx{s_idx}]"
            filter_parts.append(
                f"[{input_idx}:a]aresample=44100,aformat=channel_layouts=stereo,adelay={delay_ms}|{delay_ms},volume={vol:.2f}{lbl}"
            )
            mix_labels.append(lbl)
            input_idx += 1

    # 3. Soft ambient background music loop ducked cleanly under voiceover
    bg_mp3 = AUDIO_DIR / "bg_ambient.mp3"
    if bg_mp3.exists():
        cmd.extend(["-stream_loop", "-1", "-i", str(bg_mp3)])
        fade_out_st = max(0.0, total_dur - 1.2)
        lbl = "[bg]"
        filter_parts.append(
            f"[{input_idx}:a]aresample=44100,aformat=channel_layouts=stereo,"
            f"atrim=0:{total_dur:.3f},asetpts=PTS-STARTPTS,"
            f"afade=t=in:st=0:d=0.8,afade=t=out:st={fade_out_st:.3f}:d=1.2,volume=0.085{lbl}"
        )
        mix_labels.append(lbl)
        input_idx += 1

    n_mix = len(mix_labels)
    filter_parts.append(
        f"{''.join(mix_labels)}amix=inputs={n_mix}:duration=longest:normalize=0,alimiter=limit=0.95[aout]"
    )

    cmd.extend(
        [
            "-filter_complex",
            ";".join(filter_parts),
            "-map",
            "[aout]",
            "-t",
            f"{total_dur:.3f}",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            str(out_audio_m4a),
        ]
    )
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def build_long_video(
    script: LongVideoScript,
    theme: Theme,
    output_mp4: Path,
    thumbnail_png: Path,
    coupon_code: str | None = None,
    website: str | None = None,
    voice: str | None = None,
    rate: str | None = None,
    dry_run_silent: bool = False,
) -> Tuple[Path, Path, List[str]]:
    code = coupon_code or get_coupon_code()
    site = website or get_website()
    display_site = _clean_display_site(site)
    site_host = _site_host(site)
    tts_voice = voice or os.getenv("TTS_VOICE", "en-IN-NeerjaNeural")
    tts_rate = rate or os.getenv("TTS_RATE", "+4%")

    output_mp4 = Path(output_mp4)
    output_mp4.parent.mkdir(parents=True, exist_ok=True)
    thumbnail_png = Path(thumbnail_png)
    render_thumbnail(script, theme, code, site, thumbnail_png)

    n_slides = len(script.slides)
    with tempfile.TemporaryDirectory(prefix="longform_build_") as tmp:
        tmp_dir = Path(tmp)
        tts_paths: List[Path] = []
        durations: List[float] = []
        segment_paths: List[Path] = []
        layouts: List[str] = []

        for idx, slide in enumerate(script.slides):
            audio_mp3 = tmp_dir / f"slide_{idx:02d}.mp3"
            seg_mp4 = tmp_dir / f"segment_{idx:02d}.mp4"

            if dry_run_silent:
                _generate_silent_audio(12.0 if slide.layout == "checkout_demo" else 10.0, audio_mp3)
            else:
                if idx > 0:
                    time.sleep(0.8)
                _synthesize_tts_with_fallback(slide.voiceover, tts_voice, tts_rate, audio_mp3)

            tts_dur = _probe_duration(audio_mp3)
            # Pad start (0.45s) + end (0.75s) so crossfade transitions never overlap speech
            seg_dur = tts_dur + 1.20
            durations.append(seg_dur)
            tts_paths.append(audio_mp3)
            layouts.append(slide.layout)

            base_bg = _build_base_canvas(theme, idx, n_slides, code, display_site, site_host)
            if slide.layout == "checkout_demo":
                _render_checkout_demo_segment(
                    base_bg=base_bg,
                    slide=slide,
                    theme=theme,
                    coupon_code=code,
                    display_site=display_site,
                    site_host=site_host,
                    slide_index=idx,
                    total_slides=n_slides,
                    duration_sec=seg_dur,
                    out_mp4=seg_mp4,
                )
            else:
                _render_standard_segment(
                    base_bg=base_bg,
                    slide=slide,
                    theme=theme,
                    slide_index=idx,
                    total_slides=n_slides,
                    coupon_code=code,
                    display_site=display_site,
                    duration_sec=seg_dur,
                    tmp_dir=tmp_dir,
                    out_mp4=seg_mp4,
                )
            segment_paths.append(seg_mp4)

        # Compute exact post-xfade start times and chapters
        slide_starts: List[float] = [0.0]
        for i in range(1, n_slides):
            slide_starts.append(max(0.0, slide_starts[i - 1] + durations[i - 1] - XFADE_SEC))
        total_dur = slide_starts[-1] + durations[-1]

        chapters = [
            f"{_fmt_timestamp(t0)} {slide.chapter}"
            for t0, slide in zip(slide_starts, script.slides)
        ]

        video_only_mp4 = tmp_dir / "video_only.mp4"
        mixed_audio_m4a = tmp_dir / "mixed_audio.m4a"

        _concat_with_xfade(segment_paths, durations, video_only_mp4)
        _mix_studio_audio(
            tts_paths=tts_paths,
            slide_starts=slide_starts,
            slide_durations=durations,
            slide_layouts=layouts,
            coupon_len=len(code),
            total_dur=total_dur,
            out_audio_m4a=mixed_audio_m4a,
        )

        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(video_only_mp4),
                "-i",
                str(mixed_audio_m4a),
                "-c:v",
                "copy",
                "-c:a",
                "copy",
                "-shortest",
                "-movflags",
                "+faststart",
                str(output_mp4),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    return output_mp4, thumbnail_png, chapters
