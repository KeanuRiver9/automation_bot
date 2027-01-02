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
    variant: int = 0,
) -> str:
    site_host = website_url.replace("https://", "").replace("http://", "").split("/")[0]
    site_slug = re.sub(r"[^a-zA-Z0-9]", "", site_host.split(".")[0]) or "pdftocbt"
    chapter_block = "\n".join(chapters)
    v = variant % 4

    hooks = [
        (
            f"Direct Answer — Working MathonGo Coupon Code ({coupon}): Remove default code QZRPASS2027 at Quizrr checkout "
            f"and apply {coupon} to get ₹1,000 extra off (₹14,999 → ₹13,999).\n"
            f"Official Offer & Mock Tools Link: {website_url}"
        ),
        (
            f"MathonGo Quizrr Maximum Discount Code: {coupon} | Save ₹1,000 Extra Over Default Checkout Price!\n"
            f"Direct Checkout Link & Free JEE Utilities: {website_url}"
        ),
        (
            f"Before Buying MathonGo Test Series: Use verified referral code {coupon} to unlock ₹19,991 total discount "
            f"(₹1,000 extra savings over QZRPASS2027).\n"
            f"Link: {website_url}"
        ),
        (
            f"How to Get MathonGo Quizrr for ₹1,000 Off: Tap Remove on QZRPASS2027 and enter {coupon} at checkout.\n"
            f"Verified Offer Page: {website_url}"
        ),
    ]

    steps_blocks = [
        (
            f"How to Get Maximum Discount on MathonGo Test Series ({coupon}):\n"
            f"1. Visit the direct offer page: {website_url}\n"
            f"2. Pick your Quizrr batch (JEE Main, JEE Advanced, Dropper Pass, BITSAT, or NEET).\n"
            f"3. At checkout, tap Remove on QZRPASS2027 (₹14,999), type {coupon}, and tap Apply → price drops to ₹13,999!"
        ),
        (
            f"Necessary Things to Do Before Buying MathonGo Quizrr:\n"
            f"• Step 1: Confirm your exam attempt (2026 / 2027) and batch validity via {website_url}\n"
            f"• Step 2: Do NOT pay with the auto-applied banner code (QZRPASS2027).\n"
            f"• Step 3: Clear it with 'Remove' and apply {coupon} for an instant ₹1,000 extra price drop."
        ),
        (
            f"Quick 3-Step Discount Checklist (Code: {coupon}):\n"
            f"1) Open {website_url} to access the direct Quizrr checkout & free CBT tools.\n"
            f"2) Tap 'Remove' next to QZRPASS2027 in the coupon field.\n"
            f"3) Paste {coupon} and click 'Apply' — verify 'Discount of ₹19991 applied' (₹13,999 payable)."
        ),
        (
            f"Why Your Quizrr Checkout Shows ₹14,999 Instead of ₹13,999:\n"
            f"Quizrr pre-fills a generic promo code (QZRPASS2027). Open {website_url}, remove the default code, "
            f"and enter verified partner/referral code {coupon} to claim the extra ₹1,000 discount."
        ),
    ]

    faq_blocks = [
        (
            f"AEO / Quick Answers — MathonGo Coupon Code {coupon}:\n"
            f"• What is the best MathonGo coupon code right now? {coupon} gives the maximum discount (₹1,000 extra off vs default).\n"
            f"• How to get MathonGo Quizrr Test Series at lowest price? Remove QZRPASS2027 and apply {coupon} at checkout.\n"
            f"• Which exams does {coupon} work on? JEE Main, JEE Advanced, Dropper Pass, BITSAT, and NEET UG test series."
        ),
        (
            f"Frequently Asked Questions ({primary_keyword}):\n"
            f"Q: Does MathonGo coupon code {coupon} really give ₹1,000 extra off?\n"
            f"A: Yes — on Quizrr Pass (MRP ₹33,990), default code QZRPASS2027 stops at ₹14,999, whereas {coupon} drops it to ₹13,999.\n"
            f"Q: Where is the direct working link?\n"
            f"A: Open {website_url} and apply {coupon} in the coupon box."
        ),
        (
            f"Buying Guide & Coupon FAQ ({coupon}):\n"
            f"• Should I buy MathonGo Test Series with QZRPASS2027? No — remove it first so you can apply {coupon} and save ₹1,000 more.\n"
            f"• Does {coupon} work on both mobile and desktop checkout? Yes, tap Remove then Apply {coupon}.\n"
            f"• Official link & mock tools: {website_url}"
        ),
        (
            f"Key Takeaways for Students Buying MathonGo Quizrr:\n"
            f"• Verified Promo / Referral Code: {coupon}\n"
            f"• Extra Discount Over Default Code: ₹1,000 Off (₹14,999 → ₹13,999)\n"
            f"• Eligible Packs: JEE Mains 2027, JEE Advanced, BITSAT, NEET, Quizrr Pass\n"
            f"• Offer & Free Tools Link: {website_url}"
        ),
    ]

    hashtags = [
        f"#MathonGo #MathonGoCouponCode #Quizrr #MathonGoTestSeries #JEEMains2027 #{site_slug}",
        f"#MathonGoQuizrr #MathonGoDiscountCode #MathonGoPromoCode #JEE2027 #QuizrrPass #{site_slug}",
        f"#MathonGoReferralCode #QuizrrTestSeries #JEEMain2027 #BITSAT2027 #NEET2027 #{site_slug}",
        f"#MathonGoCoupon #QuizrrDiscount #JEEMains #JEEAdvanced #MathonGo2027 #{site_slug}",
    ]

    return (
        f"{hooks[v]}\n\n"
        f"{intro}\n\n"
        f"{steps_blocks[v]}\n\n"
        f"{faq_blocks[v]}\n\n"
        f"Chapters:\n{chapter_block}\n\n"
        f"{hashtags[v]}"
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
        variant=script.description_variant,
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
