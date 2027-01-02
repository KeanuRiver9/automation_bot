"""Main entrypoint: build today's 16:9 long-format MathonGo promo video + thumbnail and upload to YouTube."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from scripts_bank import (
    get_coupon_code,
    get_website,
    get_website_url,
    pick_daily_script_and_theme,
)
from video_builder import build_long_video


def format_description(
    intro: str,
    chapters: list[str],
    coupon: str,
    website_url: str,
    primary_keyword: str = "MathonGo Coupon Code 2027",
) -> str:
    hook = (
        f"MathonGo Coupon Code: {coupon} — Apply {coupon} on MathonGo Quizrr for Maximum Discount!\n"
        f"Direct Offer & Mock Tools Link: {website_url}"
    )
    site_host = website_url.replace("https://", "").replace("http://", "").split("/")[0]
    site_slug = re.sub(r"[^a-zA-Z0-9]", "", site_host.split(".")[0]) or "pdftocbt"
    chapter_block = "\n".join(chapters)
    body = (
        f"{intro}\n\n"
        f"Verified {primary_keyword}: {coupon}\n"
        f"Use MathonGo coupon code {coupon} at checkout to unlock the highest available discount on:\n"
        f"• MathonGo JEE Main Test Series & Quizrr Pass (2026 & 2027)\n"
        f"• MathonGo JEE Advanced Test Series\n"
        f"• MathonGo BITSAT Test Series\n"
        f"• MathonGo NEET UG Test Series\n\n"
        f"How to Apply MathonGo Coupon Code {coupon} (Extra ₹1,000 Off Step-by-Step):\n"
        f"1. Open the direct offer link: {website_url}\n"
        f"2. On Quizrr checkout, tap Remove on the default code (QZRPASS2027 at ₹14,999).\n"
        f"3. Enter referral / promo code {coupon} and tap Apply — price drops to ₹13,999 (₹1,000 extra off)!\n\n"
        f"Frequently Asked Questions (MathonGo Discount & Promo Code {coupon}):\n"
        f"• What is the best MathonGo coupon code right now? Use {coupon} for maximum savings on Quizrr.\n"
        f"• Does code {coupon} work on JEE Main, Advanced, BITSAT & NEET? Yes, apply {coupon} at checkout.\n"
        f"• Where can I find the direct link and mock tools? Visit {website_url} (bookmark it for updates)."
    )
    return (
        f"{hook}\n\n"
        f"{body}\n\n"
        f"Chapters:\n{chapter_block}\n\n"
        f"#MathonGo #MathonGoCouponCode #Quizrr #MathonGoTestSeries #JEEMains2027 #{site_slug}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate and upload a daily 16:9 long-format MathonGo Quizrr YouTube video."
    )
    parser.add_argument("--day-index", type=int, default=None, help="Override script rotation index.")
    parser.add_argument("--channel-offset", type=int, default=None, help="Per-channel rotation offset.")
    parser.add_argument("--coupon", type=str, default=None, help="Override coupon code (default: MG27P89).")
    parser.add_argument("--website", type=str, default=None, help="Override website (default: https://www.pdftocbt.in/mathongo.html).")
    parser.add_argument("--voice", type=str, default=None, help="Override edge-tts voice (default: TTS_VOICE env).")
    parser.add_argument("--rate", type=str, default=None, help="Override edge-tts speaking rate (default: TTS_RATE env).")
    parser.add_argument("--output", type=Path, default=Path("out/daily_long_video.mp4"), help="Output MP4 path.")
    parser.add_argument("--thumbnail", type=Path, default=Path("out/thumbnail.png"), help="Output 1280x720 thumbnail path.")
    parser.add_argument("--skip-upload", action="store_true", help="Generate video and thumbnail locally without uploading.")
    parser.add_argument("--dry-run-silent", action="store_true", help="Use silent audio instead of edge-tts (offline testing).")
    parser.add_argument("--privacy", type=str, default=None, help="public, unlisted, or private.")
    args = parser.parse_args()

    coupon = args.coupon or get_coupon_code()
    website = args.website or get_website()
    website_url = website if website.startswith(("http://", "https://")) else f"https://{website}"

    script, theme = pick_daily_script_and_theme(
        day_index=args.day_index,
        coupon=coupon,
        website=website,
        channel_offset=args.channel_offset,
    )

    print(
        f"Selected topic: {script.slug} | Theme: {theme.name} | Creative: {script.creative_style} | "
        f"Coupon: {coupon} | Site: {website}"
    )
    print(f"Title: {script.title}")

    mp4_path, thumb_path, chapters = build_long_video(
        script=script,
        theme=theme,
        output_mp4=args.output,
        thumbnail_png=args.thumbnail,
        coupon_code=coupon,
        website=website,
        voice=args.voice,
        rate=args.rate,
        dry_run_silent=args.dry_run_silent,
    )

    full_description = format_description(
        script.description_intro,
        chapters,
        coupon,
        website_url,
        primary_keyword=script.primary_keyword,
    )
    print(f"Video generated: {mp4_path.resolve()}")
    print(f"Thumbnail generated: {thumb_path.resolve()}")
    print("Chapters:\n" + "\n".join(chapters))

    if args.skip_upload:
        print("Skipping YouTube upload (--skip-upload enabled).")
        return

    from youtube_uploader import upload_video_with_thumbnail

    upload_video_with_thumbnail(
        video_path=mp4_path,
        thumbnail_path=thumb_path,
        title=script.title,
        description=full_description,
        tags=script.tags,
        privacy_status=args.privacy,
    )


if __name__ == "__main__":
    main()
