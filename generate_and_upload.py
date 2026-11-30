"""Main entrypoint: build today's 16:9 long-format MathonGo promo video + thumbnail and upload to YouTube."""

from __future__ import annotations

import argparse
from pathlib import Path

from scripts_bank import (
    get_coupon_code,
    get_website,
    get_website_url,
    pick_daily_script_and_theme,
)
from video_builder import build_long_video


def format_description(intro: str, chapters: list[str], coupon: str, website_url: str) -> str:
    chapter_block = "\n".join(chapters)
    return (
        f"{intro}\n\n"
        f"MathonGo Quizrr Test Series Coupon Code: {coupon}\n"
        f"Free JEE Mock Utilities & Direct Link: {website_url}\n\n"
        f"Chapters:\n{chapter_block}\n\n"
        "#JEE #JEEMains #MathonGo #Quizrr #JEETestSeries #JEEMockTest #jeemocklab"
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate and upload a daily 16:9 long-format MathonGo Quizrr YouTube video."
    )
    parser.add_argument("--day-index", type=int, default=None, help="Override script rotation index.")
    parser.add_argument("--coupon", type=str, default=None, help="Override coupon code (default: MG276VH).")
    parser.add_argument("--website", type=str, default=None, help="Override website (default: jeemocklab.in).")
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
    )

    print(f"Selected topic: {script.slug} | Theme: {theme.name} | Coupon: {coupon} | Site: {website}")
    print(f"Title: {script.title}")

    mp4_path, thumb_path, chapters = build_long_video(
        script=script,
        theme=theme,
        output_mp4=args.output,
        thumbnail_png=args.thumbnail,
        coupon_code=coupon,
        website=website,
        dry_run_silent=args.dry_run_silent,
    )

    full_description = format_description(script.description_intro, chapters, coupon, website_url)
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
