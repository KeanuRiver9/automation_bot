"""Crisp 1080p animated Quizrr checkout UI renderer for the coupon demo slide."""

from __future__ import annotations

from typing import Callable

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from scripts_bank import Slide, Theme

WIDTH = 1920
HEIGHT = 1080


def _clamp01(x: float) -> float:
    return max(0.0, min(1.0, x))


def _ease_out(t: float) -> float:
    t = _clamp01(t)
    return 1.0 - (1.0 - t) ** 3


def _blend(c1: tuple[int, int, int], c2: tuple[int, int, int], alpha: float) -> tuple[int, int, int]:
    a = _clamp01(alpha)
    return tuple(int(c1[i] * (1.0 - a) + c2[i] * a) for i in range(3))


def _draw_tap_ripple(draw: ImageDraw.ImageDraw, cx: int, cy: int, progress: float, accent: tuple[int, int, int]) -> None:
    """Draw a sleek touch ripple ring offset slightly below-right so button text stays legible."""
    if progress <= 0.0 or progress >= 1.0:
        return
    tx, ty = cx + 24, cy + 10
    r_outer = int(12 + 28 * _ease_out(progress))
    r_mid = int(6 + 14 * _ease_out(progress))
    ring_col = _blend((255, 255, 255), accent, 0.55)
    draw.ellipse([tx - r_outer, ty - r_outer, tx + r_outer, ty + r_outer], outline=ring_col, width=4)
    draw.ellipse([tx - r_mid, ty - r_mid, tx + r_mid, ty + r_mid], outline=(255, 255, 255), width=2)


def build_checkout_demo_static_bg(
    base_bg: Image.Image,
    slide: Slide,
    theme: Theme,
    coupon_code: str,
    display_site: str,
    load_font: Callable[..., ImageFont.FreeTypeFont | ImageFont.ImageFont],
    fit_font: Callable[..., ImageFont.FreeTypeFont | ImageFont.ImageFont],
) -> Image.Image:
    """Pre-render all non-animating phone/panel geometry once per slide for fast 30fps rendering."""
    img = base_bg.copy()

    # Phone frame + drop shadow (cropped local blur) - wider & sharper for mobile YouTube viewers
    px0, py0, px1, py1 = 72, 122, 676, 1022
    pad = 50
    lx0, ly0, lx1, ly1 = max(0, px0 - pad), max(0, py0 - pad), min(WIDTH, px1 + pad), min(HEIGHT, py1 + pad)
    patch = img.crop((lx0, ly0, lx1, ly1)).convert("RGBA")
    shadow = Image.new("RGBA", patch.size, (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    sdraw.rounded_rectangle(
        [px0 - lx0 + 14, py0 - ly0 + 18, px1 - lx0 + 14, py1 - ly0 + 18],
        radius=48,
        fill=(0, 0, 0, 145),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    patch = Image.alpha_composite(patch, shadow).convert("RGB")
    img.paste(patch, (lx0, ly0))

    draw = ImageDraw.Draw(img)

    # Phone outer shell + inner screen
    draw.rounded_rectangle(
        [px0, py0, px1, py1],
        radius=46,
        fill=(18, 22, 32),
        outline=_blend(theme.accent, (255, 255, 255), 0.35),
        width=4,
    )
    sx0, sy0, sx1, sy1 = px0 + 14, py0 + 14, px1 - 14, py1 - 14
    draw.rounded_rectangle([sx0, sy0, sx1, sy1], radius=34, fill=(24, 28, 38))

    # Chrome-style address bar at top of phone screen
    draw.rounded_rectangle([sx0 + 14, sy0 + 16, sx1 - 14, sy0 + 68], radius=24, fill=(42, 46, 58))
    url_txt = f"quizrr.in/pass/?coupon={coupon_code}"
    draw.text(
        ((sx0 + sx1) // 2, sy0 + 42),
        url_txt,
        font=fit_font(draw, url_txt, (sx1 - sx0) - 64, 20, min_size=13, bold=False, mono=True),
        fill=(226, 232, 240),
        anchor="mm",
    )

    # White Quizrr Checkout Modal
    mx0, my0, mx1, my1 = sx0 + 12, sy0 + 88, sx1 - 12, sy1 - 16
    draw.rounded_rectangle([mx0, my0, mx1, my1], radius=28, fill=(255, 255, 255))

    font_mtitle = load_font(26, bold=True)
    draw.text((mx0 + 24, my0 + 28), "Quizrr Pass for Droppers", font=font_mtitle, fill=(20, 24, 36), anchor="lt")
    draw.text((mx0 + 24, my0 + 60), "(Engineering 2027)", font=font_mtitle, fill=(20, 24, 36), anchor="lt")
    draw.ellipse([mx1 - 56, my0 + 22, mx1 - 22, my0 + 56], fill=(241, 245, 249))
    draw.text((mx1 - 39, my0 + 39), "×", font=load_font(24, bold=True), fill=(71, 85, 105), anchor="mm")

    # Static Stepper & Form Preview below taller coupon box
    cy1 = my0 + 356
    purple = (79, 44, 214)
    slate_dark = (30, 41, 59)
    slate_muted = (100, 116, 139)

    step_y = cy1 + 38
    mid_x = (mx0 + mx1) // 2
    draw.line([(mid_x - 65, step_y), (mid_x + 65, step_y)], fill=(203, 213, 225), width=3)
    draw.ellipse([mid_x - 84, step_y - 19, mid_x - 46, step_y + 19], fill=purple)
    draw.text((mid_x - 65, step_y), "1", font=load_font(18, bold=True), fill=(255, 255, 255), anchor="mm")
    draw.ellipse([mid_x + 46, step_y - 19, mid_x + 84, step_y + 19], fill=(226, 232, 240))
    draw.text((mid_x + 65, step_y), "2", font=load_font(18, bold=True), fill=slate_muted, anchor="mm")
    draw.text((mid_x - 65, step_y + 32), "Your Details", font=load_font(15, bold=True), fill=slate_dark, anchor="mm")
    draw.text((mid_x + 65, step_y + 32), "Address", font=load_font(15, bold=False), fill=slate_muted, anchor="mm")

    fy = step_y + 62
    for label, ph in [("Student Name *", "Your full name"), ("Email *", "you@gmail.com"), ("Mobile Number *", "+91")]:
        draw.text((mx0 + 22, fy), label, font=load_font(15, bold=True), fill=slate_dark, anchor="lt")
        draw.rounded_rectangle([mx0 + 22, fy + 22, mx1 - 22, fy + 60], radius=10, fill=(255, 255, 255), outline=(226, 232, 240), width=2)
        draw.text((mx0 + 36, fy + 41), ph, font=load_font(16, bold=False), fill=(148, 163, 184), anchor="lm")
        fy += 74

    draw.rounded_rectangle([mx0 + 22, my1 - 66, mx1 - 22, my1 - 16], radius=14, fill=(239, 68, 68))
    draw.text((mid_x, my1 - 41), "Next Step", font=load_font(22, bold=True), fill=(255, 255, 255), anchor="mm")

    # Right Side static header + bottom giant coupon banner
    rx0, rx1 = 716, WIDTH - 70
    font_badge = load_font(25, bold=True)
    badge_txt = slide.badge.upper()
    bb = draw.textbbox((0, 0), badge_txt, font=font_badge)
    bw, bh = (bb[2] - bb[0]) + 46, (bb[3] - bb[1]) + 22
    draw.rounded_rectangle([rx0, 134, rx0 + bw, 134 + bh], radius=bh // 2, fill=theme.accent)
    draw.text((rx0 + bw // 2, 134 + bh // 2), badge_txt, font=font_badge, fill=theme.accent_text, anchor="mm")

    h_text = slide.headline
    font_h1 = fit_font(draw, h_text, rx1 - rx0, 52, min_size=34, bold=True)
    draw.text((rx0, 206), h_text, font=font_h1, fill=theme.text_primary, anchor="lt")
    draw.rounded_rectangle([rx0, 276, rx0 + 140, 284], radius=4, fill=theme.accent)

    # Bottom right giant coupon banner
    bx0, by0, bx1, by1 = rx0, 712, rx1, 1002
    draw.rounded_rectangle([bx0, by0, bx1, by1], radius=28, fill=theme.panel_bg, outline=theme.accent, width=3)
    draw.rounded_rectangle([bx0 + 22, by0 + 22, bx0 + 570, by1 - 22], radius=22, fill=theme.accent, outline=theme.text_primary, width=4)
    code_cx = (bx0 + 22 + bx0 + 570) // 2
    draw.text((code_cx, by0 + 62), "USE COUPON CODE", font=load_font(24, bold=True), fill=theme.accent_text, anchor="mm")
    draw.text(
        (code_cx, by0 + 162),
        coupon_code,
        font=fit_font(draw, coupon_code, 490, 108, min_size=44, bold=True, mono=True),
        fill=theme.accent_text,
        anchor="mm",
    )

    info_cx = (bx0 + 590 + bx1 - 22) // 2
    draw.text((info_cx, by0 + 66), "EXTRA SAVINGS", font=load_font(22, bold=True), fill=theme.accent, anchor="mm")
    draw.text((info_cx, by0 + 126), "₹1,000 OFF", font=load_font(62, bold=True, body=True), fill=theme.text_primary, anchor="mm")
    draw.text((info_cx, by0 + 178), "₹14,999  to  ₹13,999", font=load_font(26, bold=True, body=True), fill=(74, 222, 128), anchor="mm")
    draw.rounded_rectangle([bx0 + 596, by0 + 208, bx1 - 24, by1 - 22], radius=14, fill=theme.card_bg, outline=theme.accent, width=2)
    link_lbl = f"Link: {display_site}"
    draw.text(
        (info_cx, by0 + 238),
        link_lbl,
        font=fit_font(draw, link_lbl, (bx1 - 24) - (bx0 + 596) - 24, 22, min_size=13, bold=True),
        fill=theme.accent,
        anchor="mm",
    )
    return img


def render_checkout_demo_frame(
    base_bg: Image.Image,
    slide: Slide,
    theme: Theme,
    coupon_code: str,
    display_site: str,
    site_host: str,
    slide_index: int,
    total_slides: int,
    t_norm: float,
    load_font: Callable[..., ImageFont.FreeTypeFont | ImageFont.ImageFont],
    fit_font: Callable[..., ImageFont.FreeTypeFont | ImageFont.ImageFont],
    static_bg: Image.Image | None = None,
) -> Image.Image:
    """Render one frame (t_norm in [0, 1]) of the animated Quizrr checkout demo."""
    if static_bg is None:
        static_bg = build_checkout_demo_static_bg(base_bg, slide, theme, coupon_code, display_site, load_font, fit_font)

    img = static_bg.copy()
    draw = ImageDraw.Draw(img)

    # Top progress bar smoothly advances across this section
    prog_start = slide_index / total_slides
    prog_end = (slide_index + 1) / total_slides
    prog_w = int(WIDTH * (prog_start + (prog_end - prog_start) * _clamp01(t_norm)))
    draw.rectangle([0, 92, WIDTH, 100], fill=_blend(theme.panel_bg, (255, 255, 255), 0.1))
    draw.rectangle([0, 92, prog_w, 100], fill=theme.accent)

    if t_norm < 0.34:
        active_step = 0
    elif t_norm < 0.74:
        active_step = 1
    else:
        active_step = 2

    # Inner Coupon Card Box coordinates inside modal (enlarged for crystal-clear code visibility)
    mx0, my0, mx1 = 98, 224, 650
    cx0, cy0, cx1, cy1 = mx0 + 16, my0 + 102, mx1 - 16, my0 + 356
    card_outline = (22, 163, 74) if t_norm >= 0.74 else (226, 232, 240)
    card_outline_w = 4 if t_norm >= 0.74 else 2
    draw.rounded_rectangle([cx0, cy0, cx1, cy1], radius=20, fill=(248, 250, 252), outline=card_outline, width=card_outline_w)

    purple = (79, 44, 214)
    green = (22, 163, 74)
    slate_dark = (30, 41, 59)
    slate_muted = (100, 116, 139)

    input_x0, input_y0, input_x1, input_y1 = cx0 + 16, cy0 + 92, cx1 - 152, cy0 + 164
    btn_x0, btn_y0, btn_x1, btn_y1 = cx1 - 138, cy0 + 92, cx1 - 16, cy0 + 164

    if t_norm < 0.34:
        draw.text((cx0 + 18, cy0 + 46), "₹14,999", font=load_font(46, bold=True, body=True), fill=purple, anchor="lm")
        draw.text((cx0 + 216, cy0 + 48), "₹33,990", font=load_font(26, bold=False, body=True), fill=slate_muted, anchor="lm")
        draw.line([(cx0 + 212, cy0 + 48), (cx0 + 320, cy0 + 48)], fill=slate_muted, width=2)

        draw.rounded_rectangle([input_x0, input_y0, input_x1, input_y1], radius=12, fill=(255, 255, 255), outline=(203, 213, 225), width=2)
        draw.text((input_x0 + 16, (input_y0 + input_y1) // 2), "QZRPASS2027", font=load_font(26, bold=True, mono=True), fill=slate_dark, anchor="lm")

        pressed = 0.27 <= t_norm <= 0.32
        btn_fill = (241, 245, 249) if pressed else (255, 255, 255)
        btn_edge = (220, 38, 38) if 0.25 <= t_norm < 0.34 else (203, 213, 225)
        draw.rounded_rectangle([btn_x0, btn_y0, btn_x1, btn_y1], radius=12, fill=btn_fill, outline=btn_edge, width=3 if pressed else 2)
        draw.text(((btn_x0 + btn_x1) // 2, (btn_y0 + btn_y1) // 2), "Remove", font=load_font(22, bold=True), fill=slate_dark, anchor="mm")

        draw.text((cx0 + 18, cy0 + 198), "Discount of ₹18991 applied", font=load_font(21, bold=True, body=True), fill=green, anchor="lm")

        if 0.26 <= t_norm < 0.34:
            _draw_tap_ripple(draw, (btn_x0 + btn_x1) // 2, (btn_y0 + btn_y1) // 2, (t_norm - 0.26) / 0.08, (239, 68, 68))

    elif t_norm < 0.74:
        draw.text((cx0 + 18, cy0 + 46), "₹33,990", font=load_font(46, bold=True, body=True), fill=purple, anchor="lm")

        is_typing = t_norm >= 0.44
        box_edge = purple if is_typing else (203, 213, 225)
        box_fill = (250, 245, 255) if is_typing else (255, 255, 255)
        draw.rounded_rectangle([input_x0, input_y0, input_x1, input_y1], radius=12, fill=box_fill, outline=box_edge, width=4 if is_typing else 2)

        if not is_typing:
            draw.text((input_x0 + 16, (input_y0 + input_y1) // 2), "Coupon Code", font=load_font(24, bold=False), fill=(148, 163, 184), anchor="lm")
        else:
            type_prog = _clamp01((t_norm - 0.44) / 0.20)
            n_chars = max(1, int(round(type_prog * len(coupon_code))))
            shown = coupon_code[:n_chars]
            cursor = "|" if (t_norm < 0.66 and int(t_norm * 30) % 2 == 0) else ""
            draw.text(
                (input_x0 + 16, (input_y0 + input_y1) // 2),
                f"{shown}{cursor}",
                font=load_font(31, bold=True, mono=True),
                fill=purple,
                anchor="lm",
            )

        pressed = 0.67 <= t_norm <= 0.72
        apply_fill = (237, 233, 254) if pressed else (255, 255, 255)
        draw.rounded_rectangle([btn_x0, btn_y0, btn_x1, btn_y1], radius=12, fill=apply_fill, outline=purple, width=3 if pressed else 2)
        draw.text(((btn_x0 + btn_x1) // 2, (btn_y0 + btn_y1) // 2), "Apply", font=load_font(22, bold=True), fill=purple, anchor="mm")

        draw.text((cx0 + 18, cy0 + 190), "Get ₹18,991 off!", font=load_font(18, bold=True, body=True), fill=slate_dark, anchor="lm")
        draw.text((cx0 + 18, cy0 + 220), "Use coupon:", font=load_font(17, bold=False), fill=slate_muted, anchor="lm")
        draw.rounded_rectangle([cx0 + 130, cy0 + 202, cx0 + 292, cy0 + 236], radius=8, fill=(241, 245, 249), outline=(203, 213, 225), width=1)
        draw.text((cx0 + 211, cy0 + 219), "QZRPASS2027", font=load_font(16, bold=True, mono=True), fill=slate_dark, anchor="mm")

        if 0.66 <= t_norm < 0.74:
            _draw_tap_ripple(draw, (btn_x0 + btn_x1) // 2, (btn_y0 + btn_y1) // 2, (t_norm - 0.66) / 0.08, purple)

    else:
        draw.text((cx0 + 18, cy0 + 46), "₹13,999", font=load_font(46, bold=True, body=True), fill=purple, anchor="lm")
        draw.text((cx0 + 216, cy0 + 48), "₹33,990", font=load_font(25, bold=False, body=True), fill=slate_muted, anchor="lm")
        draw.line([(cx0 + 212, cy0 + 48), (cx0 + 314, cy0 + 48)], fill=slate_muted, width=2)

        pop = _ease_out(_clamp01((t_norm - 0.74) / 0.08))
        if pop > 0.05:
            pill_col = _blend((255, 255, 255), (22, 163, 74), pop)
            draw.rounded_rectangle([cx1 - 204, cy0 + 20, cx1 - 14, cy0 + 68], radius=16, fill=pill_col)
            draw.text((cx1 - 109, cy0 + 44), "EXTRA ₹1,000 OFF!", font=load_font(17, bold=True, body=True), fill=(255, 255, 255), anchor="mm")

        draw.rounded_rectangle([input_x0, input_y0, input_x1, input_y1], radius=12, fill=(240, 253, 244), outline=green, width=4)
        draw.text((input_x0 + 16, (input_y0 + input_y1) // 2), coupon_code, font=load_font(31, bold=True, mono=True), fill=(20, 83, 45), anchor="lm")

        draw.rounded_rectangle([btn_x0, btn_y0, btn_x1, btn_y1], radius=12, fill=(255, 255, 255), outline=(203, 213, 225), width=2)
        draw.text(((btn_x0 + btn_x1) // 2, (btn_y0 + btn_y1) // 2), "Remove", font=load_font(22, bold=True), fill=slate_dark, anchor="mm")

        draw.text((cx0 + 18, cy0 + 202), "Discount of ₹19991 applied", font=load_font(22, bold=True, body=True), fill=green, anchor="lm")

    # Right Side 3 Animated Step Cards
    rx0, rx1 = 716, WIDTH - 70
    steps_info = [
        ("REMOVE DEFAULT CODE", "Tap Remove on QZRPASS2027 (₹14,999)"),
        (f"APPLY CODE {coupon_code}", f"Type {coupon_code} & tap Apply (link in description)"),
        ("SAVE ₹1,000 EXTRA", "Price drops ₹14,999 to ₹13,999 instantly!"),
    ]
    sy = 312
    for idx, (st_title, st_desc) in enumerate(steps_info):
        is_active = idx == active_step
        is_done = idx < active_step
        c_fill = _blend(theme.card_bg, theme.accent, 0.14) if is_active else theme.card_bg
        c_edge = theme.accent if is_active else (_blend(theme.accent, (255, 255, 255), 0.2) if is_done else _blend(theme.card_bg, (255, 255, 255), 0.14))
        c_w = 4 if is_active else 2

        card_h = 112
        draw.rounded_rectangle([rx0, sy, rx1, sy + card_h], radius=22, fill=c_fill, outline=c_edge, width=c_w)

        cx, cy = rx0 + 48, sy + card_h // 2
        badge_fill = theme.accent if (is_active or is_done) else _blend(theme.panel_bg, (255, 255, 255), 0.15)
        badge_tc = theme.accent_text if (is_active or is_done) else theme.text_primary
        draw.ellipse([cx - 24, cy - 24, cx + 24, cy + 24], fill=badge_fill)
        draw.text((cx, cy), str(idx + 1), font=load_font(26, bold=True), fill=badge_tc, anchor="mm")

        draw.text((rx0 + 92, sy + 24), st_title, font=load_font(21, bold=True), fill=theme.accent, anchor="lt")
        draw.text(
            (rx0 + 92, sy + 58),
            st_desc,
            font=fit_font(draw, st_desc, (rx1 - rx0) - 120, 28, min_size=18, bold=False, body=True),
            fill=theme.text_primary,
            anchor="lt",
        )
        sy += card_h + 18

    return img
