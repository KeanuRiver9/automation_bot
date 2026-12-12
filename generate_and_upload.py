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
        f"Get the latest {primary_keyword} (Code: {coupon}) for max discount on Quizrr. "
        f"Link & tools: {website_url}"
    )
    site_host = website_url.replace("https://", "").replace("http://", "").split("/")[0]
    site_slug = re.sub(r"[^a-zA-Z0-9]", "", site_host.split(".")[0]) or "pdftocbt"
    chapter_block = "\n".join(chapters)
    body = (
        f"{intro}\n\n"
        f"Looking for a verified MathonGo test series coupon code or MathonGo referral code? "
        f"Apply promo code {coupon} at checkout to unlock the latest MathonGo discount offer on:\n"
        f"• MathonGo JEE Main Test Series & Quizrr Pass\n"
        f"• MathonGo BITSAT Test Series\n"
        f"• MathonGo NEET Test Series\n\n"
        f"How to apply MathonGo discount code {coupon} today:\n"
        f"1. Visit {website_url} for free JEE mock utilities and the direct Quizrr link.\n"
        f"2. Select your target 2027 batch on MathonGo Quizrr.\n"
        f"3. Enter MathonGo code {coupon} in the coupon/referral box at checkout for an instant price drop.\n\n"
        f"Whether you are preparing for JEE Main, JEE Advanced, BITSAT, or NEET, bookmark {website_url} "
        f"to track your mock accuracy, practice timed CBT mock tests, analyze weak chapters, reduce negative marking, "
        f"and apply this working promo code 2027 whenever you enroll."
    )
    return (
        f"{hook}\n\n"
        f"{body}\n\n"
        f"Chapters:\n{chapter_block}\n\n"
        f"#MathonGo #MathonGoCouponCode #Quizrr #JEEMains2027 #{site_slug}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate and upload a daily 16:9 long-format MathonGo Quizrr YouTube video."
    )
    parser.add_argument("--day-index", type=int, default=None, help="Override script rotation index.")
    parser.add_argument("--channel-offset", type=int, default=None, help="Per-channel rotation offset.")
    parser.add_argument("--coupon", type=str, default=None, help="Override coupon code (default: MG27P89).")
    parser.add_argument("--website", type=str, default=None, help="Override website (default: pdftocbt.in).")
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
