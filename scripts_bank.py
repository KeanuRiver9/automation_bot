"""Rotating concise (~65-75s) SEO/AEO-optimized YouTube video scripts for multi-channel MathonGo promo."""

from __future__ import annotations

import datetime
import os
from dataclasses import dataclass, replace
from typing import List


@dataclass(frozen=True)
class Theme:
    name: str
    bg_top: tuple[int, int, int]
    bg_bottom: tuple[int, int, int]
    panel_bg: tuple[int, int, int]
    card_bg: tuple[int, int, int]
    accent: tuple[int, int, int]
    accent_text: tuple[int, int, int]
    text_primary: tuple[int, int, int]
    text_secondary: tuple[int, int, int]


THEMES: List[Theme] = [
    Theme(
        name="navy_gold",
        bg_top=(11, 19, 36),
        bg_bottom=(20, 34, 62),
        panel_bg=(24, 40, 72),
        card_bg=(32, 50, 88),
        accent=(245, 180, 45),
        accent_text=(15, 23, 42),
        text_primary=(248, 250, 252),
        text_secondary=(203, 213, 225),
    ),
    Theme(
        name="slate_emerald",
        bg_top=(12, 24, 26),
        bg_bottom=(20, 42, 44),
        panel_bg=(24, 48, 52),
        card_bg=(30, 60, 65),
        accent=(52, 211, 153),
        accent_text=(10, 24, 20),
        text_primary=(248, 250, 252),
        text_secondary=(196, 222, 218),
    ),
    Theme(
        name="midnight_sky",
        bg_top=(13, 22, 42),
        bg_bottom=(24, 42, 74),
        panel_bg=(28, 48, 84),
        card_bg=(36, 62, 104),
        accent=(56, 189, 248),
        accent_text=(12, 22, 38),
        text_primary=(248, 250, 252),
        text_secondary=(203, 213, 225),
    ),
    Theme(
        name="indigo_coral",
        bg_top=(22, 17, 44),
        bg_bottom=(40, 28, 78),
        panel_bg=(48, 34, 92),
        card_bg=(60, 42, 112),
        accent=(251, 113, 133),
        accent_text=(255, 255, 255),
        text_primary=(248, 250, 252),
        text_secondary=(216, 208, 240),
    ),
    Theme(
        name="crimson_amber",
        bg_top=(32, 12, 18),
        bg_bottom=(58, 20, 30),
        panel_bg=(68, 24, 36),
        card_bg=(86, 32, 46),
        accent=(251, 191, 36),
        accent_text=(24, 12, 14),
        text_primary=(255, 248, 246),
        text_secondary=(236, 205, 210),
    ),
    Theme(
        name="forest_lime",
        bg_top=(12, 26, 16),
        bg_bottom=(22, 48, 28),
        panel_bg=(26, 56, 34),
        card_bg=(34, 72, 44),
        accent=(163, 230, 53),
        accent_text=(14, 26, 12),
        text_primary=(248, 252, 246),
        text_secondary=(204, 228, 206),
    ),
    Theme(
        name="obsidian_cyan",
        bg_top=(14, 18, 28),
        bg_bottom=(24, 34, 50),
        panel_bg=(30, 42, 62),
        card_bg=(38, 54, 78),
        accent=(34, 211, 238),
        accent_text=(10, 20, 30),
        text_primary=(245, 250, 255),
        text_secondary=(195, 215, 230),
    ),
    Theme(
        name="royal_violet",
        bg_top=(24, 14, 42),
        bg_bottom=(46, 24, 76),
        panel_bg=(56, 30, 92),
        card_bg=(70, 38, 114),
        accent=(244, 114, 182),
        accent_text=(24, 10, 32),
        text_primary=(252, 246, 255),
        text_secondary=(222, 206, 242),
    ),
]

THUMBNAIL_CREATIVES: List[str] = [
    "hero_center",
    "split_badge",
    "diagonal_card",
    "ribbon_top",
]


@dataclass(frozen=True)
class Slide:
    chapter: str
    badge: str
    headline: str
    bullets: List[str]
    voiceover: str
    layout: str = "content"  # "title", "content", "checkout_demo", "cta"


@dataclass(frozen=True)
class LongVideoScript:
    slug: str
    primary_keyword: str
    title: str
    thumb_top: str
    thumb_main: str
    description_intro: str
    tags: List[str]
    slides: List[Slide]
    creative_style: str = "hero_center"
    description_variant: int = 0


def trim_tags_to_limit(tags: List[str], max_chars: int = 480) -> List[str]:
    """Deduplicate tags and keep total YouTube tag budget safely under 500 chars."""
    result: List[str] = []
    seen: set[str] = set()
    used = 0
    for raw in tags:
        tag = raw.strip()
        key = tag.lower()
        if not tag or key in seen:
            continue
        cost = len(tag) + (3 if " " in tag else 1)
        if used + cost > max_chars:
            continue
        seen.add(key)
        result.append(tag)
        used += cost
    return result


def get_coupon_code() -> str:
    return os.getenv("COUPON_CODE", "MG27P89").strip()


def get_website() -> str:
    return os.getenv("PROMO_WEBSITE", "https://www.pdftocbt.in/mathongo.html").strip()


def _clean_site(website: str) -> str:
    cleaned = website.strip()
    for prefix in ("https://", "http://"):
        if cleaned.lower().startswith(prefix):
            cleaned = cleaned[len(prefix) :]
            break
    return cleaned.rstrip("/")


def _site_host(website: str) -> str:
    return _clean_site(website).split("/")[0]


def get_website_url() -> str:
    site = get_website()
    if site.startswith("http://") or site.startswith("https://"):
        return site
    return f"https://{site}"


def _coupon_steps_slide(code: str, site: str) -> Slide:
    display_site = _clean_site(site)
    host = _site_host(site)
    return Slide(
        chapter=f"Live Demo: Apply {code} for ₹1,000 Extra Off",
        badge="LIVE CHECKOUT DEMO • EXTRA ₹1,000 OFF",
        headline=f"Remove QZRPASS2027 & Apply {code}",
        bullets=[
            "On Quizrr checkout, default code QZRPASS2027 shows ₹14,999 — tap Remove.",
            f"Type {code} in the Coupon Code box (direct link on {display_site}).",
            "Tap Apply: price drops from ₹14,999 to ₹13,999 — ₹1,000 extra savings!",
        ],
        voiceover=(
            "Watch how to unlock the extra 1,000 rupees discount right at Quizrr checkout. "
            f"Open the link on {host} in the description. You will see the default code "
            "QZRPASS 2027 applied at 14,999 rupees. Tap Remove, type coupon code "
            f"{code}, and hit Apply. The price immediately drops to 13,999 rupees, saving 1,000 rupees extra!"
        ),
        layout="checkout_demo",
    )


def _cta_slide(code: str, site: str) -> Slide:
    display_site = _clean_site(site)
    host = _site_host(site)
    return Slide(
        chapter=f"Use Code {code} & Description Link",
        badge="SAVE ₹1,000 EXTRA TODAY",
        headline=f"Use Code: {code}",
        bullets=[
            f"Direct Link in Description: {display_site}",
            f"Verified MathonGo Quizrr Coupon Code: {code} (₹1,000 Extra Off)",
        ],
        voiceover=(
            f"So remember: open {host} from the description, remove the default code, "
            f"and apply coupon code {code} to get MathonGo Quizrr for 1,000 rupees extra off. "
            "Subscribe for verified updates and best of luck!"
        ),
        layout="cta",
    )


def build_long_scripts(coupon: str | None = None, website: str | None = None) -> List[LongVideoScript]:
    code = coupon or get_coupon_code()
    raw_site = website or get_website()
    site = _clean_site(raw_site)
    site_host = _site_host(raw_site)

    # Rotating topic definitions: concise 4-slide buyer-intent scripts (~65-75s total)
    # (slug, primary_keyword, title, thumb_top, thumb_main, desc_intro, hook_slide, checklist_slide, extra_tags)
    raw_topics = [
        (
            "must_watch_before_buying_mathongo",
            "Must Watch Before Buying MathonGo Test Series",
            f"Must Watch Before Buying MathonGo Test Series | Code {code} (₹1,000 Extra Off)",
            "MUST WATCH BEFORE BUYING",
            "₹1,000 EXTRA OFF",
            f"Must watch before buying the MathonGo Quizrr Test Series: avoid paying ₹1,000 extra by removing the default code and applying {code}.",
            Slide(
                chapter="Must Watch Before Buying MathonGo Test Series",
                badge="MUST WATCH BEFORE BUYING",
                headline="Stop! Do This Before Buying MathonGo Quizrr",
                bullets=[
                    "90% of students pay ₹1,000 extra because of the auto-applied checkout code.",
                    f"Use verified code {code} to drop Quizrr Pass from ₹14,999 to ₹13,999.",
                    "See the 2-step checklist + live checkout proof in under 60 seconds.",
                ],
                voiceover=(
                    "Planning to buy the MathonGo Quizrr Test Series? Wait thirty seconds before you pay! "
                    f"Most students miss an extra 1,000 rupees discount. Here is what to check first and how to apply code {code}."
                ),
                layout="title",
            ),
            Slide(
                chapter="3 Checks Before Paying on Quizrr",
                badge="PRE-BUYING CHECKLIST",
                headline="3 Necessary Checks Before Checkout",
                bullets=[
                    "Confirm your target batch: JEE Main, Dropper Pass, Advanced, BITSAT, or NEET.",
                    "Do NOT check out with the default code QZRPASS2027 (it leaves ₹1,000 on the table).",
                    f"Always use the verified link on {site} and apply code {code}.",
                ],
                voiceover=(
                    "Before paying, verify three things: pick your exact target exam batch, never leave "
                    f"the default code QZRPASS 2027 active at checkout, and use the link on {site_host} with code {code}."
                ),
            ),
            ["must watch before buying mathongo test series", "mathongo test series buying guide"],
        ),
        (
            "necessary_things_before_buying_quizrr",
            "Necessary Things Before Buying MathonGo Test Series",
            f"Necessary Things to Do Before Buying MathonGo Test Series | Coupon {code}",
            "DO THIS BEFORE BUYING",
            "SAVE ₹1,000 NOW",
            f"Necessary things to do before buying MathonGo Quizrr Test Series in 2027—including batch checks and applying coupon code {code} for ₹1,000 extra off.",
            Slide(
                chapter="Necessary Things Before Buying MathonGo",
                badge="BUYER CHECKLIST 2027",
                headline="Necessary Things to Do Before Buying Quizrr",
                bullets=[
                    "Check batch validity, test-reset options, and included chapter tests first.",
                    f"Swap the default promo code for {code} to unlock maximum discount.",
                    "Saves ₹1,000 instantly on top of MathonGo's listed offer.",
                ],
                voiceover=(
                    "Here are the necessary things every student should do before buying the MathonGo Quizrr Test Series "
                    f"so you pick the right pack and claim the maximum 1,000 rupees extra discount with code {code}."
                ),
                layout="title",
            ),
            Slide(
                chapter="Verify Batch, Validity & Coupon Code",
                badge="BEFORE YOU PAY",
                headline="Check These 3 Details First",
                bullets=[
                    "Match your attempt year (2026 or 2027) and exam stream before checkout.",
                    "Use the real NTA-style CBT interface & chapter-wise analytics tools.",
                    f"Remove QZRPASS2027 and enter {code} for the lowest checkout price.",
                ],
                voiceover=(
                    "First, double-check your exam year and stream inside Quizrr. Second, ensure your pack "
                    f"includes full CBT mocks and chapter analytics. Third, replace the default code with {code} before paying."
                ),
            ),
            ["necessary things to do before buying mathongo test series", "mathongo quizrr checklist"],
        ),
        (
            "how_to_get_maximum_discount_mathongo",
            "How to Get MathonGo Test Series at Maximum Discount",
            f"How to Get MathonGo Test Series at Maximum Discount | Code {code} (₹1,000 Off)",
            "MAXIMUM DISCOUNT GUIDE",
            "LOWEST QUIZRR PRICE",
            f"Step-by-step guide on how to get the MathonGo Quizrr Test Series at maximum discount using coupon code {code} for ₹1,000 extra off.",
            Slide(
                chapter="How to Get MathonGo at Maximum Discount",
                badge="MAXIMUM DISCOUNT 2027",
                headline="Get MathonGo Test Series at Maximum Discount",
                bullets=[
                    "Standard checkout price shows ₹14,999 with the pre-filled promo code.",
                    f"Replacing it with {code} drops the final price to ₹13,999.",
                    "Works across JEE Main, JEE Advanced, BITSAT, and NEET packs.",
                ],
                voiceover=(
                    "Want the MathonGo Quizrr Test Series at the absolute lowest price? Do not settle for the "
                    f"default 14,999 price tag—apply coupon code {code} to cut another 1,000 rupees instantly."
                ),
                layout="title",
            ),
            Slide(
                chapter="Why Default Checkout Isn't Maximum Discount",
                badge="HIDDEN DISCOUNT SECRET",
                headline="Why Most Students Miss ₹1,000 Off",
                bullets=[
                    "Quizrr pre-applies a generic banner coupon (QZRPASS2027) automatically.",
                    "You must tap 'Remove' before the Coupon Code input box unlocks.",
                    f"Entering {code} activates the higher referral discount tier immediately.",
                ],
                voiceover=(
                    "Quizrr automatically pre-fills a generic code called QZRPASS 2027. Until you tap Remove, "
                    f"you cannot enter {code}, which is why most students miss out on the extra 1,000 rupees discount."
                ),
            ),
            ["how to get mathongo test series at maximum discount", "mathongo maximum discount code"],
        ),
        (
            "quizrr_1000_off_coupon_proof",
            "How to Get Quizrr Series for ₹1000 Off",
            f"How to Get MathonGo Quizrr Series for ₹1,000 Off | Apply Coupon Code {code}",
            "QUIZRR ₹1,000 EXTRA OFF",
            "LIVE PRICE DROP",
            f"Learn how to get the MathonGo Quizrr Test Series for ₹1,000 extra off at checkout by applying verified coupon code {code}.",
            Slide(
                chapter="How to Get Quizrr Series for ₹1,000 Off",
                badge="₹1,000 EXTRA DISCOUNT",
                headline="How to Get Quizrr Series for ₹1,000 Off",
                bullets=[
                    "Live screen proof: ₹14,999 drops straight down to ₹13,999.",
                    f"Verified working code for 2026 & 2027 batches: {code}.",
                    f"Direct checkout link & free mock tools available on {site}.",
                ],
                voiceover=(
                    "In this quick video, see exact proof of how to get the MathonGo Quizrr Test Series for "
                    f"1,000 rupees extra off using verified coupon code {code}."
                ),
                layout="title",
            ),
            Slide(
                chapter="₹14,999 vs ₹13,999 Price Breakdown",
                badge="INSTANT SAVINGS",
                headline="₹14,999 Drops to ₹13,999 in 10 Seconds",
                bullets=[
                    "MRP ₹33,990 → Default code gives ₹18,991 off (₹14,999 payable).",
                    f"Code {code} gives ₹19,991 off — ₹13,999 payable (₹1,000 more saved).",
                    "Same full Quizrr Pass features, tests, and mentor analytics.",
                ],
                voiceover=(
                    "With the default code, you only save 18,991 rupees and pay 14,999. Switching to code "
                    f"{code} increases your discount to 19,991 rupees, dropping your bill to 13,999."
                ),
            ),
            ["how to get quizrr series for 1000 off", "quizrr 1000 off coupon code"],
        ),
        (
            "dont_buy_quizrr_without_code",
            "MathonGo Coupon Code",
            f"MathonGo Coupon Code {code} | Don't Buy Quizrr Test Series Before Watching This",
            "DON'T PAY FULL PRICE",
            "USE CODE FOR ₹1,000 OFF",
            f"Don't buy the MathonGo Quizrr Test Series before watching this quick coupon guide—apply {code} to get ₹1,000 extra discount.",
            Slide(
                chapter="Don't Buy Quizrr Before Watching This",
                badge="STOP OVERPAYING",
                headline="Don't Buy Quizrr Without Checking This",
                bullets=[
                    "Always verify your coupon box before clicking 'Next Step' on payment.",
                    f"Code {code} beats the default site banner discount by ₹1,000.",
                    "Takes less than 15 seconds to swap at checkout.",
                ],
                voiceover=(
                    "If you are about to click Next Step on MathonGo Quizrr checkout, pause! Make sure you swap "
                    f"out the default coupon for code {code} to save 1,000 rupees extra."
                ),
                layout="title",
            ),
            Slide(
                chapter="Why Checking the Coupon Box Matters",
                badge="SMART STUDENT TIP",
                headline="One Quick Tap Saves You ₹1,000",
                bullets=[
                    "Default banners never show the highest partner/referral discount.",
                    f"Visit {site} for the direct offer link and free JEE mock utilities.",
                    f"Enter {code} cleanly in uppercase after tapping Remove.",
                ],
                voiceover=(
                    f"Default banners rarely show the highest discount. Visit {site_host} from the description, "
                    f"tap Remove on the checkout popup, and enter {code} to lock in the extra savings."
                ),
            ),
            ["mathongo coupon code working", "mathongo quizrr discount trick"],
        ),
        (
            "live_discount_proof_mathongo",
            "MathonGo Quizrr Coupon Code",
            f"MathonGo Quizrr Test Series Coupon Code {code} | Live ₹1,000 Discount Proof",
            "VERIFIED WORKING CODE",
            "LIVE PROOF 2027",
            f"Live checkout proof for MathonGo Quizrr Test Series coupon code {code} showing ₹1,000 extra savings over the default discount.",
            Slide(
                chapter="MathonGo Quizrr Coupon Code Live Proof",
                badge="VERIFIED WORKING 2027",
                headline=f"Live Proof: Code {code} Saves ₹1,000 Extra",
                bullets=[
                    "Tested live on Quizrr Pass for Droppers & 2027 batches.",
                    "Total discount jumps from ₹18,991 to ₹19,991 instantly.",
                    f"Bookmark {site} for always-updated working codes.",
                ],
                voiceover=(
                    f"Looking for proof that MathonGo coupon code {code} actually works? Watch our live checkout "
                    "walkthrough showing the total discount jump to 19,991 rupees."
                ),
                layout="title",
            ),
            Slide(
                chapter="What Works With This Coupon",
                badge="ALL QUIZRR BATCHES",
                headline="Eligible MathonGo Quizrr Batches",
                bullets=[
                    "JEE Main & JEE Advanced Test Series + Quizrr Pass (2026 & 2027).",
                    "BITSAT Full-Length Speed & Bonus Question Test Series.",
                    f"NEET UG NCERT-Focused Mock Series — all eligible with {code}.",
                ],
                voiceover=(
                    "This code works across JEE Main, JEE Advanced, Quizrr Pass, BITSAT, and NEET UG test series "
                    f"batches—just enter {code} in the coupon field."
                ),
            ),
            ["mathongo quizrr coupon code live proof", "mathongo discount proof"],
        ),
        (
            "five_mistakes_buying_mathongo",
            "Mistakes Before Buying MathonGo Test Series",
            f"5 Mistakes Before Buying MathonGo Quizrr Test Series | Use Code {code}",
            "AVOID THESE MISTAKES",
            "SAVE ₹1,000 ON QUIZRR",
            f"Avoid common mistakes students make before buying MathonGo Quizrr Test Series, and apply coupon code {code} for ₹1,000 extra off.",
            Slide(
                chapter="Mistakes Before Buying MathonGo Quizrr",
                badge="AVOID BUYING MISTAKES",
                headline="Mistakes to Avoid Before Buying Quizrr",
                bullets=[
                    "Mistake 1: Paying with the pre-filled default code instead of removing it.",
                    "Mistake 2: Buying the wrong target year or missing Quizrr Pass.",
                    f"Fix both in 30 seconds and save ₹1,000 extra with code {code}.",
                ],
                voiceover=(
                    "Before buying the MathonGo Test Series, avoid the biggest checkout mistakes that cost "
                    f"students 1,000 rupees extra—and see how code {code} fixes it immediately."
                ),
                layout="title",
            ),
            Slide(
                chapter="Quick Pre-Purchase Checklist",
                badge="SMART BUYER GUIDE",
                headline="Do These 3 Things Before Checkout",
                bullets=[
                    "Check whether you need standalone JEE Main or the full Quizrr Pass bundle.",
                    "Use the official link in description so your batch options load cleanly.",
                    f"Tap Remove on QZRPASS2027 and apply {code} before entering your details.",
                ],
                voiceover=(
                    "First, check whether you want standalone mocks or the full Quizrr Pass. Next, open the "
                    f"description link, tap Remove on QZRPASS 2027, and apply {code} before filling your details."
                ),
            ),
            ["mistakes before buying mathongo test series", "mathongo quizrr pass review"],
        ),
        (
            "remove_default_code_save_1000",
            "MathonGo Coupon Code 2027",
            f"MathonGo Coupon Code 2027 | Remove Default Code & Save ₹1,000 Extra ({code})",
            "COUPON CODE 2027",
            "REMOVE DEFAULT CODE",
            f"Latest MathonGo coupon code 2027 ({code}): remove the default checkout code QZRPASS2027 to get ₹1,000 extra off on Quizrr.",
            Slide(
                chapter="MathonGo Coupon Code 2027 Secret",
                badge="LATEST 2027 OFFER",
                headline=f"MathonGo Coupon Code 2027: {code}",
                bullets=[
                    "Default code QZRPASS2027 locks your price at ₹14,999.",
                    f"Removing it and applying {code} unlocks ₹13,999 pricing.",
                    f"Step-by-step instructions + link on {site}.",
                ],
                voiceover=(
                    f"Here is the latest working MathonGo coupon code for 2027: {code}. Let me show you why "
                    "removing the default code drops your checkout total by another 1,000 rupees."
                ),
                layout="title",
            ),
            Slide(
                chapter="Default Code vs Verified Referral Code",
                badge="SIDE-BY-SIDE COMPARISON",
                headline="QZRPASS2027 vs Coupon Code " + code,
                bullets=[
                    "Default code (QZRPASS2027): ₹14,999 total (₹18,991 discount).",
                    f"Verified code ({code}): ₹13,999 total (₹19,991 discount).",
                    "Zero difference in batch access — you simply keep ₹1,000 in your pocket.",
                ],
                voiceover=(
                    f"Side by side, QZRPASS 2027 leaves you at 14,999 rupees, while {code} drops it to "
                    "13,999 rupees for the exact same batch access."
                ),
            ),
            ["mathongo coupon code 2027", "qzrpass2027 vs referral code"],
        ),
        (
            "jee_main_mathongo_must_watch",
            "MathonGo JEE Main Test Series Coupon Code",
            f"MathonGo JEE Main Test Series Coupon Code {code} | Must Watch Before Buying",
            "JEE MAIN TEST SERIES",
            "MAX DISCOUNT CODE",
            f"Must watch before buying the MathonGo JEE Main Test Series: key features to check and how coupon code {code} gives ₹1,000 extra discount.",
            Slide(
                chapter="MathonGo JEE Main Coupon Code Intro",
                badge="JEE MAIN 2026-2027",
                headline="Buying MathonGo JEE Main Test Series?",
                bullets=[
                    "Includes full CBT mocks, predicted shifts, and error-pattern analytics.",
                    f"Apply code {code} at checkout for ₹1,000 extra off over default pricing.",
                    f"Free JEE Main CBT utilities also linked on {site}.",
                ],
                voiceover=(
                    "Buying the MathonGo JEE Main Test Series? Watch this quick guide to check what is included "
                    f"and use coupon code {code} for an extra 1,000 rupees discount."
                ),
                layout="title",
            ),
            Slide(
                chapter="What to Check for JEE Main Buyers",
                badge="JEE MAIN CHECKLIST",
                headline="Maximize Your JEE Main Test Series Value",
                bullets=[
                    "Check Session 1 + Session 2 coverage and chapter-wise practice tests.",
                    "Pair Quizrr mocks with your weak-chapter revision schedule.",
                    f"Remove QZRPASS2027 at checkout and apply {code} before paying.",
                ],
                voiceover=(
                    "Verify that your JEE Main pack covers both Session 1 and Session 2, then make sure to "
                    f"remove QZRPASS 2027 at checkout and apply code {code}."
                ),
            ),
            ["mathongo jee main test series coupon code", "quizrr jee main discount"],
        ),
        (
            "jee_dropper_mathongo_discount",
            "MathonGo Dropper Test Series Coupon Code",
            f"MathonGo JEE Dropper Test Series Discount | Save ₹1,000 Extra With {code}",
            "JEE DROPPER PASS",
            "SAVE ₹1,000 EXTRA",
            f"Get ₹1,000 extra off on MathonGo Quizrr Pass for Droppers (Engineering 2027) using coupon code {code}.",
            Slide(
                chapter="MathonGo Dropper Pass Coupon Intro",
                badge="DROPPER PASS 2027",
                headline="Quizrr Pass for Droppers: Save ₹1,000 Extra",
                bullets=[
                    "Dropper Pass lists at ₹33,990 — default code cuts it to ₹14,999.",
                    f"Swapping to {code} drops it further to ₹13,999.",
                    "Exact live demonstration shown next.",
                ],
                voiceover=(
                    "Planning to enroll in Quizrr Pass for Droppers? Do not pay 14,999 rupees—watch how "
                    f"applying coupon code {code} drops it straight to 13,999 rupees."
                ),
                layout="title",
            ),
            Slide(
                chapter="Why Droppers Pick Quizrr Pass",
                badge="DROPPER ADVANTAGE",
                headline="Everything Inside Quizrr Dropper Pass",
                bullets=[
                    "Full-syllabus CBT mocks + part tests + topic-wise weak-spot reports.",
                    "Realistic NTA difficulty calibration for 99+ percentile targeting.",
                    f"Direct link on {site} + verified coupon {code} at checkout.",
                ],
                voiceover=(
                    "Quizrr Pass gives droppers full-syllabus mocks, part tests, and detailed accuracy reports. "
                    f"Just grab the link on {site_host} and apply {code} to save 1,000 rupees extra."
                ),
            ),
            ["mathongo dropper test series coupon code", "quizrr pass for droppers discount"],
        ),
        (
            "quizrr_pass_maximum_discount_trick",
            "MathonGo Quizrr Pass Coupon Code",
            f"MathonGo Quizrr Pass Coupon Code {code} | Maximum Discount Trick 2027",
            "QUIZRR PASS DISCOUNT",
            "CHECKOUT TRICK 2027",
            f"Simple checkout trick for MathonGo Quizrr Pass coupon code {code} to unlock maximum discount and ₹1,000 extra savings.",
            Slide(
                chapter="Quizrr Pass Maximum Discount Trick",
                badge="QUIZRR PASS 2027",
                headline="The 15-Second Quizrr Pass Discount Trick",
                bullets=[
                    "Most students never click 'Remove' on the pre-filled coupon field.",
                    f"Clearing it and applying {code} adds an extra ₹1,000 discount.",
                    "Works on both mobile and desktop Quizrr checkout.",
                ],
                voiceover=(
                    "Here is a 15-second checkout trick on MathonGo Quizrr Pass: clear the pre-filled coupon, "
                    f"enter {code}, and immediately unlock 1,000 rupees extra savings."
                ),
                layout="title",
            ),
            Slide(
                chapter="Verify Your Final Price Before Paying",
                badge="PRICE CHECK",
                headline="Confirm ₹19,991 Total Discount Line",
                bullets=[
                    "Look for the green text below the box: 'Discount of ₹19991 applied'.",
                    "Confirm payable amount updates from ₹14,999 to ₹13,999.",
                    f"Use the description link ({site}) to open checkout directly.",
                ],
                voiceover=(
                    "Before submitting your details, verify the green confirmation line shows the upgraded "
                    f"discount and your price updated to 13,999 rupees using code {code}."
                ),
            ),
            ["mathongo quizrr pass coupon code", "quizrr pass discount trick"],
        ),
        (
            "jee_advanced_mathongo_buying_guide",
            "MathonGo JEE Advanced Coupon Code",
            f"MathonGo JEE Advanced Test Series Coupon Code {code} | Buying Checklist",
            "JEE ADVANCED TEST SERIES",
            "CODE FOR ₹1,000 OFF",
            f"Essential buying checklist for the MathonGo JEE Advanced Test Series plus verified coupon code {code} for ₹1,000 extra off.",
            Slide(
                chapter="MathonGo JEE Advanced Coupon Intro",
                badge="JEE ADVANCED 2027",
                headline="Before Buying MathonGo JEE Advanced Series",
                bullets=[
                    "Paper 1 + Paper 2 simulated mocks with partial-marking accuracy tracking.",
                    f"Apply code {code} to get ₹1,000 extra off at Quizrr checkout.",
                    f"Check description link ({site}) before enrolling.",
                ],
                voiceover=(
                    "Before enrolling in MathonGo's JEE Advanced Test Series, check this quick buying checklist "
                    f"and use coupon code {code} for 1,000 rupees extra off."
                ),
                layout="title",
            ),
            Slide(
                chapter="Key Features for JEE Advanced",
                badge="ADVANCED CHECKLIST",
                headline="What to Verify Before Checkout",
                bullets=[
                    "Ensure multi-correct, integer, and matrix-match mocks are included.",
                    "Check if Quizrr Pass bundles both JEE Main & Advanced for better value.",
                    f"Remove QZRPASS2027 and enter {code} for the maximum price drop.",
                ],
                voiceover=(
                    "Check whether your target bundle includes both JEE Main and Advanced Paper 1 and 2 mocks, "
                    f"then remove QZRPASS 2027 and enter {code} at checkout."
                ),
            ),
            ["mathongo jee advanced coupon code", "mathongo jee advanced test series discount"],
        ),
        (
            "bitsat_mathongo_1000_off",
            "MathonGo BITSAT Test Series Coupon Code",
            f"MathonGo BITSAT Test Series Coupon Code {code} | Get ₹1,000 Off at Checkout",
            "BITSAT TEST SERIES",
            "SAVE ₹1,000 EXTRA",
            f"How to buy the MathonGo BITSAT Test Series at maximum discount using verified coupon code {code} for ₹1,000 extra off.",
            Slide(
                chapter="MathonGo BITSAT Coupon Code Intro",
                badge="BITSAT 2027 OFFER",
                headline="MathonGo BITSAT Test Series: Save ₹1,000",
                bullets=[
                    "Practice 130-question speed drills + 12 extra bonus questions.",
                    f"Apply coupon code {code} at Quizrr checkout for maximum discount.",
                    f"Direct offer link available on {site}.",
                ],
                voiceover=(
                    "Preparing for BITSAT and planning to buy MathonGo's BITSAT Test Series? Here is how to get "
                    f"it at maximum discount using verified coupon code {code}."
                ),
                layout="title",
            ),
            Slide(
                chapter="BITSAT Buying Checklist",
                badge="SPEED & ACCURACY",
                headline="Why BITSAT Aspirants Use Quizrr",
                bullets=[
                    "Includes English Proficiency & Logical Reasoning full mock sets.",
                    "Tracks time spent per question so you unlock the 12 bonus questions.",
                    f"Swap out default checkout code for {code} to save ₹1,000 extra.",
                ],
                voiceover=(
                    "MathonGo's BITSAT series tracks your per-question speed and bonus-question timing. Before "
                    f"paying, swap the default checkout code for {code} to unlock the extra discount."
                ),
            ),
            ["mathongo bitsat test series coupon code", "bitsat quizrr discount code"],
        ),
        (
            "neet_mathongo_max_discount",
            "MathonGo NEET Test Series Coupon Code",
            f"MathonGo NEET Test Series Coupon Code {code} | How to Claim Maximum Discount",
            "NEET TEST SERIES",
            "MAX DISCOUNT 2027",
            f"Claim maximum discount on the MathonGo NEET Test Series at checkout by applying verified coupon code {code}.",
            Slide(
                chapter="MathonGo NEET Coupon Code Intro",
                badge="NEET UG 2027",
                headline="MathonGo NEET Test Series Discount Guide",
                bullets=[
                    "NCERT-aligned Physics, Chemistry & Biology full-syllabus mocks.",
                    f"Apply coupon code {code} at checkout to unlock extra savings.",
                    f"Direct link and free tools linked on {site}.",
                ],
                voiceover=(
                    "Buying the MathonGo NEET Test Series? Watch how to apply coupon code "
                    f"{code} at checkout to claim the maximum available discount."
                ),
                layout="title",
            ),
            Slide(
                chapter="NEET Pre-Purchase Checklist",
                badge="NEET CHECKLIST",
                headline="Before Enrolling in NEET Test Series",
                bullets=[
                    "Confirm NCERT line-by-line coverage and assertion-reason practice sets.",
                    "Review your question-wise time analysis after every Sunday mock.",
                    f"Tap Remove on the default promo code and apply {code} cleanly.",
                ],
                voiceover=(
                    "Confirm your NEET pack covers NCERT line-by-line and assertion-reason questions, then tap "
                    f"Remove on the default checkout code and apply {code}."
                ),
            ),
            ["mathongo neet test series coupon code", "mathongo neet discount"],
        ),
        (
            "best_mathongo_referral_promo_code",
            "Best MathonGo Referral & Promo Code",
            f"Best MathonGo Referral & Promo Code {code} | Verified Working ₹1,000 Off",
            "BEST REFERRAL CODE",
            "VERIFIED ₹1,000 OFF",
            f"Best working MathonGo referral and promo code {code} for 2026-2027—save ₹1,000 extra on Quizrr Pass and all test series.",
            Slide(
                chapter="Best MathonGo Referral Code Intro",
                badge="VERIFIED REFERRAL CODE",
                headline=f"Best Working MathonGo Promo Code: {code}",
                bullets=[
                    "Verified working referral code giving ₹1,000 extra off over default offer.",
                    "Works instantly at Quizrr checkout with no minimum hassle.",
                    f"Direct link & free JEE utilities available via {site}.",
                ],
                voiceover=(
                    f"Searching for a working MathonGo referral or promo code? Use {code} at Quizrr checkout "
                    "to get 1,000 rupees extra off over the default website discount."
                ),
                layout="title",
            ),
            Slide(
                chapter="How Referral Code Unlocks Extra Savings",
                badge="REFERRAL BENEFIT",
                headline="Get Maximum Savings in 3 Easy Taps",
                bullets=[
                    f"Open {site} from the description to launch the Quizrr pass page.",
                    "Tap Remove on the auto-applied QZRPASS2027 coupon.",
                    f"Enter {code} and tap Apply to see the instant ₹1,000 price drop.",
                ],
                voiceover=(
                    f"Just open {site_host} from the description, tap Remove on the auto-applied code, and "
                    f"apply {code} to watch the price drop by 1,000 rupees."
                ),
            ),
            ["best mathongo referral code", "mathongo promo code 2027"],
        ),
        (
            "honest_buying_guide_mathongo_quizrr",
            "MathonGo Test Series Buying Guide",
            f"MathonGo Test Series Honest Buying Guide + Working Coupon Code {code}",
            "HONEST BUYING GUIDE",
            "PLUS ₹1,000 OFF CODE",
            f"Short honest buying guide for MathonGo Quizrr Test Series—who should buy it, what to check first, and how to use code {code} for ₹1,000 off.",
            Slide(
                chapter="MathonGo Test Series Buying Guide Intro",
                badge="HONEST BUYING GUIDE",
                headline="Should You Buy MathonGo Quizrr? + ₹1,000 Off",
                bullets=[
                    "Worth it if you want NTA-calibrated mocks + chapter-wise error analytics.",
                    "Don't pay ₹14,999 — drop it to ₹13,999 before completing payment.",
                    f"Verified working code: {code} (direct link on {site}).",
                ],
                voiceover=(
                    "Wondering whether MathonGo Quizrr is worth buying—and how to pay the lowest price? "
                    f"Here is a 60-second checklist plus working coupon code {code} for 1,000 rupees extra off."
                ),
                layout="title",
            ),
            Slide(
                chapter="Who Gets the Most Out of Quizrr",
                badge="WHO SHOULD BUY",
                headline="Make Sure It Fits Your Prep Plan",
                bullets=[
                    "Best for students taking 2+ timed CBT mocks per week with deep review.",
                    "Includes video/text solutions and percentile predictors per test.",
                    f"Apply {code} after removing QZRPASS2027 to save ₹1,000 extra.",
                ],
                voiceover=(
                    "Quizrr works best when you take regular timed mocks and review every mistake. When you "
                    f"check out, remove QZRPASS 2027 and apply {code} to save 1,000 rupees extra."
                ),
            ),
            ["mathongo test series honest review", "should i buy mathongo quizrr test series"],
        ),
    ]

    scripts: List[LongVideoScript] = []
    for idx, (slug, primary_keyword, title, t_top, t_main, desc_intro, hook_slide, check_slide, extra_tags) in enumerate(raw_topics):
        # Rotate tag priority order per topic so every upload has distinct tag metadata
        core_tags = [
            f"MathonGo coupon code {code}",
            code,
            primary_keyword,
            *extra_tags,
            "MathonGo coupon code",
            "MathonGo coupon code 2027",
            "MathonGo Quizrr coupon code",
            "MathonGo test series coupon code",
            "how to get MathonGo test series at maximum discount",
            "MathonGo Quizrr 1000 off",
            "MathonGo discount code",
            "MathonGo promo code",
            "MathonGo referral code",
            "Quizrr coupon code",
            site_host,
        ]
        # Shift non-lead tags slightly by idx so tags vary across videos
        if len(core_tags) > 6:
            rotated_tail = core_tags[5 + (idx % 5) :] + core_tags[5 : 5 + (idx % 5)]
            tags = trim_tags_to_limit(core_tags[:5] + rotated_tail)
        else:
            tags = trim_tags_to_limit(core_tags)

        scripts.append(
            LongVideoScript(
                slug=slug,
                primary_keyword=primary_keyword,
                title=title[:100],
                thumb_top=t_top,
                thumb_main=t_main,
                description_intro=desc_intro,
                tags=tags,
                slides=[
                    hook_slide,
                    check_slide,
                    _coupon_steps_slide(code, raw_site),
                    _cta_slide(code, raw_site),
                ],
                description_variant=idx,
            )
        )
    return scripts


def pick_daily_script_and_theme(
    day_index: int | None = None,
    coupon: str | None = None,
    website: str | None = None,
    channel_offset: int | None = None,
) -> tuple[LongVideoScript, Theme]:
    scripts = build_long_scripts(coupon=coupon, website=website)
    offset = int(os.getenv("CHANNEL_OFFSET", "0")) if channel_offset is None else channel_offset
    if day_index is None:
        now = datetime.datetime.now(datetime.timezone.utc)
        slot = 0 if now.hour < 10 else 1
        base_slot = (now.timetuple().tm_yday * 2) + slot
        effective_index = (base_slot * 4) + offset
    else:
        effective_index = day_index + offset

    creative = THUMBNAIL_CREATIVES[effective_index % len(THUMBNAIL_CREATIVES)]
    script = replace(
        scripts[effective_index % len(scripts)],
        creative_style=creative,
        description_variant=effective_index,
    )
    theme = THEMES[effective_index % len(THEMES)]
    return script, theme
