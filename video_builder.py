"""Zero-cost 1920x1080 (16:9) long-format YouTube video & 1280x720 thumbnail builder."""

from __future__ import annotations

import asyncio
import os
import random
import subprocess
import tempfile
import textwrap
import time
from pathlib import Path
from typing import List, Tuple

from PIL import Image, ImageDraw, ImageFont

from scripts_bank import LongVideoScript, Slide, Theme, get_coupon_code, get_website

WIDTH = 1920
HEIGHT = 1080
THUMB_W = 1280
THUMB_H = 720

FONT_BOLD_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]

FONT_REG_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "C:/Windows/Fonts/arial.ttf",
]


def _load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = FONT_BOLD_CANDIDATES if bold else FONT_REG_CANDIDATES
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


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
    return tuple(int(base[i] * (1 - alpha) + overlay[i] * alpha) for i in range(3))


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


def render_slide_frame(
    slide: Slide,
    theme: Theme,
    slide_index: int,
    total_slides: int,
    coupon_code: str,
    website: str,
    out_png: Path,
) -> Path:
    display_site = _clean_display_site(website)
    site_host = _site_host(website)
    img = _vertical_gradient(WIDTH, HEIGHT, theme.bg_top, theme.bg_bottom)
    draw = ImageDraw.Draw(img)

    # Subtle corner accents
    glow = _blend(theme.bg_top, theme.accent, 0.12)
    draw.ellipse([WIDTH - 420, -180, WIDTH + 220, 460], fill=glow)
    draw.ellipse([-260, HEIGHT - 340, 260, HEIGHT + 180], fill=glow)

    # Top header bar
    draw.rectangle([0, 0, WIDTH, 92], fill=_blend(theme.bg_top, (0, 0, 0), 0.25))
    font_nav = _load_font(26, bold=True)
    draw.text((64, 46), f"MATHONGO QUIZRR  •  {site_host.upper()}", font=font_nav, fill=theme.text_secondary, anchor="lm")
    draw.text((WIDTH - 64, 46), f"SECTION {slide_index + 1} / {total_slides}", font=font_nav, fill=theme.accent, anchor="rm")

    # Top progress bar right under header
    progress_w = int(WIDTH * (slide_index + 1) / total_slides)
    draw.rectangle([0, 92, WIDTH, 100], fill=_blend(theme.panel_bg, (255, 255, 255), 0.1))
    draw.rectangle([0, 92, progress_w, 100], fill=theme.accent)

    if slide.layout == "cta":
        # Centered high-impact CTA layout with giant coupon code
        font_badge = _load_font(28, bold=True)
        badge_txt = slide.badge.upper()
        bb = draw.textbbox((0, 0), badge_txt, font=font_badge)
        bw, bh = (bb[2] - bb[0]) + 60, (bb[3] - bb[1]) + 28
        bx0 = (WIDTH - bw) // 2
        draw.rounded_rectangle([bx0, 145, bx0 + bw, 145 + bh], radius=bh // 2, fill=theme.accent)
        draw.text((WIDTH // 2, 145 + bh // 2), badge_txt, font=font_badge, fill=theme.accent_text, anchor="mm")

        # Main CTA card
        draw.rounded_rectangle(
            [160, 235, WIDTH - 160, 915],
            radius=36,
            fill=theme.panel_bg,
            outline=theme.accent,
            width=4,
        )
        draw.text(
            (WIDTH // 2, 300),
            "APPLY VERIFIED MATHONGO COUPON CODE",
            font=_load_font(32, bold=True),
            fill=theme.text_secondary,
            anchor="mm",
        )

        # Giant coupon code card (visible from far away)
        draw.rounded_rectangle(
            [260, 350, WIDTH - 260, 585],
            radius=30,
            fill=theme.accent,
            outline=theme.text_primary,
            width=5,
        )
        draw.text(
            (WIDTH // 2, 468),
            coupon_code,
            font=_fit_font(draw, coupon_code, 1280, 168, min_size=64),
            fill=theme.accent_text,
            anchor="mm",
        )

        # Clean link strip (fitted so long paths never overflow)
        draw.rounded_rectangle(
            [260, 615, WIDTH - 260, 710],
            radius=22,
            fill=theme.card_bg,
            outline=theme.accent,
            width=3,
        )
        cta_link_txt = f"Link in Description: {display_site}"
        draw.text(
            (WIDTH // 2, 662),
            cta_link_txt,
            font=_fit_font(draw, cta_link_txt, 1340, 38, min_size=20),
            fill=theme.text_primary,
            anchor="mm",
        )

        font_sub = _load_font(32, bold=False)
        y_b = 762
        for item in slide.bullets[:2]:
            for line in textwrap.wrap(item, width=68):
                draw.text((WIDTH // 2, y_b), line, font=font_sub, fill=theme.text_secondary, anchor="mm")
                y_b += 46
            y_b += 6
    else:
        # 2-column widescreen presentation layout: Left main content + Right persistent promo sidebar
        left_x0, left_x1 = 70, 1280
        side_x0, side_x1 = 1330, WIDTH - 70

        # Badge pill
        font_badge = _load_font(26, bold=True)
        badge_txt = slide.badge.upper()
        bb = draw.textbbox((0, 0), badge_txt, font=font_badge)
        bw, bh = (bb[2] - bb[0]) + 48, (bb[3] - bb[1]) + 24
        draw.rounded_rectangle([left_x0, 155, left_x0 + bw, 155 + bh], radius=bh // 2, fill=theme.accent)
        draw.text((left_x0 + bw // 2, 155 + bh // 2), badge_txt, font=font_badge, fill=theme.accent_text, anchor="mm")

        # Headline
        font_h1 = _load_font(62 if slide.layout == "title" else 56, bold=True)
        h_lines = textwrap.wrap(slide.headline, width=30)
        y_cur = 255
        for line in h_lines:
            draw.text((left_x0, y_cur), line, font=font_h1, fill=theme.text_primary, anchor="lt")
            y_cur += 74

        # Accent rule
        y_cur += 14
        draw.rounded_rectangle([left_x0, y_cur, left_x0 + 140, y_cur + 8], radius=4, fill=theme.accent)
        y_cur += 44

        # Bullet cards
        font_bullet = _load_font(32, bold=False)
        font_num = _load_font(28, bold=True)
        for idx, bullet in enumerate(slide.bullets):
            wrapped = textwrap.wrap(bullet, width=54)
            card_h = max(112, 40 + len(wrapped) * 44)
            draw.rounded_rectangle(
                [left_x0, y_cur, left_x1, y_cur + card_h],
                radius=22,
                fill=theme.card_bg,
                outline=_blend(theme.card_bg, (255, 255, 255), 0.14),
                width=2,
            )
            # Number badge circle
            cx, cy = left_x0 + 48, y_cur + card_h // 2
            draw.ellipse([cx - 24, cy - 24, cx + 24, cy + 24], fill=theme.accent)
            draw.text((cx, cy), str(idx + 1), font=font_num, fill=theme.accent_text, anchor="mm")

            # Bullet text vertically centered
            text_block_h = len(wrapped) * 44
            ty = y_cur + (card_h - text_block_h) // 2 + 4
            for line in wrapped:
                draw.text((left_x0 + 96, ty), line, font=font_bullet, fill=theme.text_primary, anchor="lt")
                ty += 44

            y_cur += card_h + 22

        # Right-hand persistent Coupon & Website Sidebar Card
        draw.rounded_rectangle(
            [side_x0, 155, side_x1, 955],
            radius=30,
            fill=theme.panel_bg,
            outline=theme.accent,
            width=3,
        )
        side_cx = (side_x0 + side_x1) // 2

        font_side_kicker = _load_font(24, bold=True)
        font_side_title = _load_font(38, bold=True)
        font_side_body = _load_font(26, bold=False)

        draw.text((side_cx, 215), "OFFICIAL DISCOUNT CODE", font=font_side_kicker, fill=theme.accent, anchor="mm")
        draw.text((side_cx, 272), "MathonGo Quizrr", font=font_side_title, fill=theme.text_primary, anchor="mm")
        draw.text((side_cx, 318), "Test Series 2026-27", font=_load_font(30, bold=True), fill=theme.text_secondary, anchor="mm")

        # Huge high-contrast coupon code highlight box (readable from far away)
        draw.rounded_rectangle(
            [side_x0 + 24, 365, side_x1 - 24, 625],
            radius=26,
            fill=theme.accent,
            outline=theme.text_primary,
            width=4,
        )
        draw.text((side_cx, 412), "USE COUPON CODE", font=_load_font(26, bold=True), fill=theme.accent_text, anchor="mm")
        draw.text(
            (side_cx, 520),
            coupon_code,
            font=_fit_font(draw, coupon_code, 430, 114, min_size=48),
            fill=theme.accent_text,
            anchor="mm",
        )

        # Website highlight box (auto-fitted so long URLs never overflow)
        draw.rounded_rectangle(
            [side_x0 + 24, 655, side_x1 - 24, 785],
            radius=22,
            fill=theme.card_bg,
            outline=_blend(theme.accent, (255, 255, 255), 0.25),
            width=2,
        )
        draw.text((side_cx, 692), "LINK IN DESCRIPTION", font=_load_font(21, bold=True), fill=theme.text_secondary, anchor="mm")
        draw.text(
            (side_cx, 742),
            display_site,
            font=_fit_font(draw, display_site, 424, 34, min_size=18),
            fill=theme.accent,
            anchor="mm",
        )

        # Sidebar footer note
        note_lines = textwrap.wrap(
            "Apply at Quizrr checkout for maximum discount. Direct link in description.",
            width=28,
        )
        ny = 824
        for line in note_lines:
            draw.text((side_cx, ny), line, font=font_side_body, fill=theme.text_secondary, anchor="mm")
            ny += 36

    # Subtle bottom footer bar
    font_foot = _load_font(22, bold=False)
    draw.text(
        (WIDTH // 2, HEIGHT - 34),
        f"MathonGo Quizrr Coupon: {coupon_code}  •  Offer Link: {display_site}  •  Check Description",
        font=font_foot,
        fill=theme.text_secondary,
        anchor="mm",
    )

    img.save(out_png, format="PNG")
    return out_png


def _fit_font(
    draw: ImageDraw.ImageDraw,
    text: str,
    max_width: int,
    max_size: int,
    min_size: int = 24,
    bold: bool = True,
) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    size = max_size
    while size >= min_size:
        font = _load_font(size, bold=bold)
        bb = draw.textbbox((0, 0), text, font=font)
        if (bb[2] - bb[0]) <= max_width:
            return font
        size -= 4
    return _load_font(min_size, bold=bold)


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
    style = getattr(script, "creative_style", "hero_center")

    if style == "split_badge":
        draw.ellipse([-140, -140, 420, 420], fill=_blend(theme.bg_top, theme.accent, 0.16))
        # Full-width top bar
        draw.rectangle([0, 0, THUMB_W, 118], fill=_blend(theme.bg_top, (0, 0, 0), 0.3))
        draw.rectangle([0, 114, THUMB_W, 122], fill=theme.accent)
        top_txt = f"MATHONGO QUIZRR COUPON CODE  •  {script.thumb_top}"
        draw.text(
            (THUMB_W // 2, 58),
            top_txt,
            font=_fit_font(draw, top_txt, THUMB_W - 80, 34),
            fill=theme.text_primary,
            anchor="mm",
        )

        # Left column: MAX DISCOUNT + website
        draw.rounded_rectangle([48, 152, 588, 630], radius=28, fill=theme.panel_bg, outline=theme.accent, width=4)
        draw.rounded_rectangle([90, 184, 546, 236], radius=26, fill=theme.card_bg, outline=theme.accent, width=2)
        draw.text((318, 210), "VERIFIED 2027 OFFER", font=_load_font(24, bold=True), fill=theme.accent, anchor="mm")
        draw.text((318, 322), "MAX", font=_load_font(104, bold=True), fill=theme.accent, anchor="mm")
        draw.text((318, 424), "DISCOUNT", font=_load_font(76, bold=True), fill=theme.text_primary, anchor="mm")
        draw.rounded_rectangle([84, 508, 552, 594], radius=20, fill=theme.card_bg, outline=theme.accent, width=3)
        draw.text((318, 551), display_site, font=_fit_font(draw, display_site, 430, 36, min_size=16), fill=theme.accent, anchor="mm")

        # Right column: Huge highlighted coupon code card
        draw.rounded_rectangle([616, 152, THUMB_W - 48, 630], radius=32, fill=theme.accent, outline=theme.text_primary, width=5)
        rcx = (616 + THUMB_W - 48) // 2
        draw.text((rcx, 224), "USE COUPON CODE", font=_load_font(34, bold=True), fill=theme.accent_text, anchor="mm")
        draw.text(
            (rcx, 382),
            coupon_code,
            font=_fit_font(draw, coupon_code, 550, 152),
            fill=theme.accent_text,
            anchor="mm",
        )
        draw.rounded_rectangle([676, 512, THUMB_W - 108, 592], radius=22, fill=theme.bg_top)
        draw.text(
            (rcx, 552),
            script.thumb_main,
            font=_fit_font(draw, script.thumb_main, 430, 32),
            fill=theme.text_primary,
            anchor="mm",
        )

        bottom_line = f"Apply Code {coupon_code} at Quizrr Checkout  •  Link in Description"
        draw.text(
            (THUMB_W // 2, 674),
            bottom_line,
            font=_fit_font(draw, bottom_line, THUMB_W - 100, 28, min_size=18),
            fill=theme.text_secondary,
            anchor="mm",
        )

    elif style == "diagonal_card":
        draw.polygon([(0, 420), (THUMB_W, 180), (THUMB_W, THUMB_H), (0, THUMB_H)], fill=_blend(theme.bg_bottom, theme.accent, 0.14))
        draw.rounded_rectangle([28, 28, THUMB_W - 28, THUMB_H - 28], radius=26, outline=theme.accent, width=5)

        # Top corner pills
        draw.rounded_rectangle([60, 56, 760, 126], radius=22, fill=theme.card_bg, outline=theme.accent, width=3)
        draw.text((410, 91), script.thumb_top, font=_fit_font(draw, script.thumb_top, 640, 32), fill=theme.text_primary, anchor="mm")
        draw.rounded_rectangle([786, 56, THUMB_W - 60, 126], radius=22, fill=theme.accent)
        draw.text((1003, 91), "MAX DISCOUNT", font=_load_font(38, bold=True), fill=theme.accent_text, anchor="mm")

        draw.text(
            (THUMB_W // 2, 182),
            "MATHONGO QUIZRR COUPON CODE",
            font=_fit_font(draw, "MATHONGO QUIZRR COUPON CODE", THUMB_W - 120, 44),
            fill=theme.accent,
            anchor="mm",
        )

        # Layered shadow + giant code card
        draw.rounded_rectangle([104, 244, THUMB_W - 76, 514], radius=34, fill=_blend(theme.bg_top, (0, 0, 0), 0.5))
        draw.rounded_rectangle([84, 226, THUMB_W - 96, 496], radius=34, fill=theme.accent, outline=theme.text_primary, width=5)
        draw.text(
            (THUMB_W // 2 - 6, 362),
            coupon_code,
            font=_fit_font(draw, coupon_code, 980, 184),
            fill=theme.accent_text,
            anchor="mm",
        )

        # Bottom info strip
        draw.rounded_rectangle([84, 538, THUMB_W - 96, 650], radius=22, fill=theme.panel_bg, outline=theme.accent, width=3)
        bottom_txt = f"MAX DISCOUNT  |  {display_site}  |  {script.thumb_main}"
        draw.text(
            (THUMB_W // 2 - 6, 594),
            bottom_txt,
            font=_fit_font(draw, bottom_txt, 1020, 38, min_size=18),
            fill=theme.text_primary,
            anchor="mm",
        )

    elif style == "ribbon_top":
        # Full-bleed accent top banner
        draw.rectangle([0, 0, THUMB_W, 152], fill=theme.accent)
        draw.text(
            (THUMB_W // 2, 58),
            "MAX DISCOUNT  •  MATHONGO COUPON CODE",
            font=_fit_font(draw, "MAX DISCOUNT  •  MATHONGO COUPON CODE", THUMB_W - 80, 42),
            fill=theme.accent_text,
            anchor="mm",
        )
        draw.text(
            (THUMB_W // 2, 114),
            script.thumb_top,
            font=_fit_font(draw, script.thumb_top, THUMB_W - 120, 30),
            fill=theme.accent_text,
            anchor="mm",
        )

        # Dark stage + inner highlighted code card
        draw.rounded_rectangle([68, 184, THUMB_W - 68, 560], radius=32, fill=theme.panel_bg, outline=theme.accent, width=4)
        draw.text(
            (THUMB_W // 2, 228),
            "APPLY COUPON CODE AT CHECKOUT",
            font=_load_font(28, bold=True),
            fill=theme.text_secondary,
            anchor="mm",
        )
        draw.rounded_rectangle([136, 264, THUMB_W - 136, 488], radius=28, fill=theme.accent, outline=theme.text_primary, width=5)
        draw.text(
            (THUMB_W // 2, 376),
            coupon_code,
            font=_fit_font(draw, coupon_code, 940, 176),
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

        # Bottom website pill
        draw.rounded_rectangle([140, 586, THUMB_W - 140, 678], radius=24, fill=theme.card_bg, outline=theme.accent, width=3)
        site_txt = f"LINK IN DESCRIPTION: {display_site}"
        draw.text(
            (THUMB_W // 2, 632),
            site_txt,
            font=_fit_font(draw, site_txt, 920, 38, min_size=18),
            fill=theme.text_primary,
            anchor="mm",
        )

    else:
        # "hero_center": Centered mega coupon card + MAX DISCOUNT bar
        draw.ellipse([THUMB_W - 420, -140, THUMB_W + 140, 420], fill=_blend(theme.bg_top, theme.accent, 0.22))
        draw.ellipse([-160, THUMB_H - 360, 320, THUMB_H + 120], fill=_blend(theme.bg_bottom, theme.accent, 0.14))
        draw.rounded_rectangle([32, 32, THUMB_W - 32, THUMB_H - 32], radius=28, outline=theme.accent, width=6)

        font_top = _load_font(34, bold=True)
        bb = draw.textbbox((0, 0), script.thumb_top, font=font_top)
        bw, bh = (bb[2] - bb[0]) + 64, (bb[3] - bb[1]) + 24
        draw.rounded_rectangle(
            [(THUMB_W - bw) // 2, 68, (THUMB_W + bw) // 2, 68 + bh],
            radius=bh // 2,
            fill=theme.card_bg,
            outline=theme.accent,
            width=3,
        )
        draw.text((THUMB_W // 2, 68 + bh // 2), script.thumb_top, font=font_top, fill=theme.accent, anchor="mm")

        draw.rounded_rectangle(
            [100, 155, THUMB_W - 100, 405],
            radius=32,
            fill=theme.accent,
            outline=theme.text_primary,
            width=5,
        )
        draw.text(
            (THUMB_W // 2, 200),
            "USE MATHONGO COUPON CODE",
            font=_load_font(28, bold=True),
            fill=theme.accent_text,
            anchor="mm",
        )
        draw.text(
            (THUMB_W // 2, 310),
            coupon_code,
            font=_fit_font(draw, coupon_code, 1000, 180),
            fill=theme.accent_text,
            anchor="mm",
        )

        draw.rounded_rectangle(
            [100, 432, THUMB_W - 100, 552],
            radius=24,
            fill=theme.card_bg,
            outline=theme.accent,
            width=4,
        )
        hero_bar_txt = f"MAX DISCOUNT  •  {display_site}"
        draw.text(
            (THUMB_W // 2, 492),
            hero_bar_txt,
            font=_fit_font(draw, hero_bar_txt, 1020, 52, min_size=20),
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


def _synthesize_tts_with_fallback(text: str, voice: str, rate: str, out_mp3: Path) -> None:
    """Synthesize speech with edge-tts retries, alternate voice fallback, and gTTS safety fallback."""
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
    for candidate_voice in candidates:
        for attempt in range(3):
            try:
                asyncio.run(_synthesize_edge_tts(text, candidate_voice, rate, out_mp3))
                if out_mp3.exists() and out_mp3.stat().st_size > 0:
                    return
            except Exception as exc:  # noqa: BLE001 - handle transient WS/rate-limit errors from edge-tts
                last_err = exc
                wait_sec = (2 ** attempt) + random.uniform(0.3, 1.2)
                print(
                    f"TTS retry ({candidate_voice}, attempt {attempt + 1}/3) after error: "
                    f"{type(exc).__name__}: {exc}"
                )
                time.sleep(wait_sec)

    # Cloud runner IPs (e.g., GitHub Actions) are sometimes blocked by Microsoft's TTS endpoint;
    # fall back to gTTS with channel-distinct accents so the daily upload still succeeds.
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
    tts_voice = voice or os.getenv("TTS_VOICE", "en-IN-NeerjaNeural")
    tts_rate = rate or os.getenv("TTS_RATE", "+4%")

    output_mp4 = Path(output_mp4)
    output_mp4.parent.mkdir(parents=True, exist_ok=True)
    thumbnail_png = Path(thumbnail_png)
    render_thumbnail(script, theme, code, site, thumbnail_png)

    chapters: List[str] = []
    elapsed = 0.0

    with tempfile.TemporaryDirectory(prefix="longform_build_") as tmp:
        tmp_dir = Path(tmp)
        segment_paths: List[Path] = []

        for idx, slide in enumerate(script.slides):
            frame_png = tmp_dir / f"slide_{idx:02d}.png"
            audio_mp3 = tmp_dir / f"slide_{idx:02d}.mp3"
            seg_mp4 = tmp_dir / f"segment_{idx:02d}.mp4"

            render_slide_frame(
                slide=slide,
                theme=theme,
                slide_index=idx,
                total_slides=len(script.slides),
                coupon_code=code,
                website=site,
                out_png=frame_png,
            )

            if dry_run_silent:
                _generate_silent_audio(22.0, audio_mp3)
            else:
                if idx > 0:
                    time.sleep(0.8)
                _synthesize_tts_with_fallback(slide.voiceover, tts_voice, tts_rate, audio_mp3)

            duration = _probe_duration(audio_mp3) + 0.6
            chapters.append(f"{_fmt_timestamp(elapsed)} {slide.chapter}")
            elapsed += duration

            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-loop",
                    "1",
                    "-i",
                    str(frame_png),
                    "-i",
                    str(audio_mp3),
                    "-c:v",
                    "libx264",
                    "-tune",
                    "stillimage",
                    "-r",
                    "30",
                    "-c:a",
                    "aac",
                    "-b:a",
                    "192k",
                    "-pix_fmt",
                    "yuv420p",
                    "-t",
                    f"{duration:.2f}",
                    "-vf",
                    f"scale={WIDTH}:{HEIGHT}",
                    str(seg_mp4),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            segment_paths.append(seg_mp4)

        concat_file = tmp_dir / "concat.txt"
        concat_file.write_text(
            "\n".join(f"file '{p.as_posix()}'" for p in segment_paths),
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
                str(concat_file),
                "-c",
                "copy",
                "-movflags",
                "+faststart",
                str(output_mp4),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    return output_mp4, thumbnail_png, chapters
