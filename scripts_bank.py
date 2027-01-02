"""Rotating long-format (16:9, ~2-3 min) YouTube video scripts for multi-channel MathonGo promo."""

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
    layout: str = "content"  # "title", "content", "cta"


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
        chapter=f"How to Apply {code} for ₹1,000 Extra Off",
        badge="LIVE CHECKOUT DEMO • EXTRA ₹1,000 OFF",
        headline=f"Remove QZRPASS2027 & Apply {code}",
        bullets=[
            "On Quizrr checkout, default code QZRPASS2027 shows ₹14,999 — tap Remove.",
            f"Type {code} in the Coupon Code box (or use the link on {display_site}).",
            "Tap Apply: price drops from ₹14,999 to ₹13,999 — ₹1,000 extra savings!",
        ],
        voiceover=(
            "Now watch closely how to get an extra 1,000 rupees off at Quizrr checkout. "
            "First, open the direct link on "
            f"{host} from the description below. On the checkout screen, you will see the default "
            "code QZRPASS 2027 applied at 14,999 rupees. Simply tap Remove to clear it, "
            f"then type coupon code {code} into the box and tap Apply. "
            "Your price instantly drops to 13,999 rupees, unlocking an extra 1,000 rupees discount!"
        ),
        layout="checkout_demo",
    )


def _cta_slide(code: str, site: str) -> Slide:
    display_site = _clean_site(site)
    host = _site_host(site)
    return Slide(
        chapter=f"Quizrr Discount Checklist & {host}",
        badge="START PRACTICING SMARTER",
        headline=f"Use Code: {code}",
        bullets=[
            f"Direct Offer Link in Description: {display_site}",
            f"Verified MathonGo Quizrr Coupon Code: {code}",
            "Bookmark the description link and start your next timed mock this week.",
        ],
        voiceover=(
            f"To wrap up, check out {host} using the link in the description, and whenever you enroll "
            f"in the MathonGo Quizrr Test Series, apply coupon code {code} for the maximum available "
            "discount. Subscribe for daily exam strategies, and all the best for your preparation!"
        ),
        layout="cta",
    )


def build_long_scripts(coupon: str | None = None, website: str | None = None) -> List[LongVideoScript]:
    code = coupon or get_coupon_code()
    raw_site = website or get_website()
    site = _clean_site(raw_site)
    site_host = _site_host(raw_site)

    base_tags = trim_tags_to_limit(
        [
            "MathonGo coupon code",
            "MathonGo coupon code 2026",
            "MathonGo coupon code 2027",
            "MathonGo Quizrr coupon code",
            "MathonGo test series coupon code",
            "MathonGo discount code",
            "MathonGo promo code",
            "MathonGo referral code",
            f"MathonGo coupon code {code}",
            code,
            "Quizrr coupon code",
            "Quizrr Pass coupon code",
            "MathonGo JEE Main coupon code",
            "MathonGo BITSAT coupon code",
            "MathonGo NEET coupon code",
            "mathongo discount",
            site_host,
        ]
    )

    topics = [
        (
            "complete_quizrr_review",
            "MathonGo Coupon Code",
            f"MathonGo Coupon Code {code} | MathonGo Quizrr Test Series Discount Code 2026-2027",
            "BEST TEST SERIES DISCOUNT",
            "QUIZRR 2027 GUIDE",
            f"Complete breakdown of why MathonGo Quizrr is rated the best JEE test series, how to pair it with {site}, and how to apply coupon code {code} for maximum discount.",
            [
                Slide(
                    chapter="MathonGo Quizrr Best Test Series Coupon Intro",
                    badge="JEE MOCK TEST MASTERCLASS",
                    headline="Why Mock Tests Decide Your JEE Percentile",
                    bullets=[
                        "Syllabus coverage alone rarely crosses 98 percentile without timed practice.",
                        f"Today: Why MathonGo Quizrr stands out + free mock tools on {site}.",
                        f"Plus step-by-step guide to save with coupon code {code}.",
                    ],
                    voiceover=(
                        "Welcome back! If you are preparing for JEE Mains, reading notes and solving "
                        "untimed questions is only half the battle. In the next two minutes, we cover "
                        f"why MathonGo's Quizrr test series leads the pack, how to pair it with {site}, "
                        f"and how to apply coupon code {code} for the maximum discount."
                    ),
                    layout="title",
                ),
                Slide(
                    chapter="Why Relevance Matters",
                    badge="PROBLEM WITH GENERIC MOCKS",
                    headline="Avoid Outdated or Overly Tough Test Series",
                    bullets=[
                        "Many coaching tests reuse 5-year-old patterns that miss recent NTA shifts.",
                        "Overly difficult mocks trigger panic; overly easy mocks create false confidence.",
                        "Quizrr stays calibrated around current JEE Mains weightage and lengthy Maths.",
                    ],
                    voiceover=(
                        "The biggest trap students fall into is picking an outdated test series. Overly "
                        "tough coaching papers wreck your confidence, while overly easy ones hide weak "
                        "spots. MathonGo Quizrr stays aligned with recent NTA difficulty, NCERT-heavy "
                        "Chemistry, and realistic lengthy Mathematics."
                    ),
                ),
                Slide(
                    chapter="Deep Post-Test Analytics",
                    badge="DATA-DRIVEN IMPROVEMENT",
                    headline="Turn Every 3-Hour Mock Into +20 Marks",
                    bullets=[
                        "Question-by-question time tracking reveals hidden time-sinks immediately.",
                        "Chapter-wise accuracy charts show exactly which topics need revision.",
                        "Compare your attempt pacing against top percentile benchmarks.",
                    ],
                    voiceover=(
                        "What separates Quizrr from a plain PDF paper is the analytics dashboard. After "
                        "every test, you see exact minutes spent per question, chapters causing negative "
                        "marks, and easy questions you accidentally left unread."
                    ),
                ),
                _coupon_steps_slide(code, site),
                _cta_slide(code, site),
            ],
        ),
        (
            "90_to_99_percentile_blueprint",
            "MathonGo Quizrr Coupon Code",
            f"MathonGo Quizrr Coupon Code {code} | Maximum Discount on JEE Test Series 2027",
            "90 TO 99 %ILE BLUEPRINT",
            "SAVE ON QUIZRR",
            f"A practical mock test analysis blueprint to push your JEE Mains score past 99 percentile using MathonGo Quizrr (code {code}) and {site}.",
            [
                Slide(
                    chapter="MathonGo Coupon Code 2027 Intro",
                    badge="JEE PERCENTILE BLUEPRINT",
                    headline="How to Jump From 90 to 99 Percentile",
                    bullets=[
                        "Most students stay stuck at 110–130 marks despite studying 10 hours a day.",
                        "The gap between 90 and 99 percentile is usually strategy, not syllabus.",
                        f"Learn the exact mock-review loop with {site} and code {code}.",
                    ],
                    voiceover=(
                        "Stuck around 110 to 130 marks in JEE mocks even after studying all day? Jumping "
                        "from 90 to 99 percentile rarely requires obscure chapters—it comes from fixing "
                        f"how you attempt and review every test. Let's walk through it with {site}."
                    ),
                    layout="title",
                ),
                Slide(
                    chapter="The 3-Bucket Error Audit",
                    badge="STEP 1 • ERROR CLASSIFICATION",
                    headline="Sort Every Wrong Question Into 3 Buckets",
                    bullets=[
                        "Bucket 1: Silly calculation or misreading errors (easiest +25 marks).",
                        "Bucket 2: Formula forgotten under time pressure (fix with 15-min flashcards).",
                        "Bucket 3: True conceptual gaps (revise theory + solve 20 PYQs).",
                    ],
                    voiceover=(
                        "Right after finishing a mock, spend ninety minutes sorting wrong and skipped "
                        "questions into silly slips, forgotten formulas, and concept gaps. Fixing Bucket 1 "
                        "errors alone typically adds twenty to twenty-five marks within three mocks."
                    ),
                ),
                Slide(
                    chapter="High-ROI Chapter Targeting",
                    badge="STEP 2 • SMART REVISION",
                    headline="Fix High-Weightage Chapters First",
                    bullets=[
                        "Quizrr's chapter accuracy report highlights high-yield weak topics automatically.",
                        "Re-test weak chapters with 60-minute timed chapter tests before the next full mock.",
                        f"Use {site} to map how each 10-mark gain shifts your expected percentile.",
                    ],
                    voiceover=(
                        "Next, use Quizrr's chapter-wise accuracy chart to spot high-weightage topics "
                        "below seventy percent accuracy. Re-test those chapters immediately and track your "
                        f"score progression with {site}."
                    ),
                ),
                _coupon_steps_slide(code, site),
                _cta_slide(code, site),
            ],
        ),
        (
            "3_hour_time_management",
            "MathonGo Quizrr Pass Coupon Code",
            f"MathonGo Quizrr Pass Coupon Code {code} | MathonGo Test Series Promo Code 2027",
            "3-HOUR JEE TIME SPLIT",
            "45-60-75 MIN",
            f"Master the proven 45-60-75 minute JEE Mains time split, practice it on MathonGo Quizrr with code {code}, and benchmark scores on {site}.",
            [
                Slide(
                    chapter="MathonGo Quizrr Pass Coupon Code Intro",
                    badge="EXAM DAY PACING",
                    headline="Master the 3-Hour JEE Mains Clock",
                    bullets=[
                        "Poor time pacing leaves 5 to 8 easy questions completely unread.",
                        "Learn the 45–60–75 minute subject split used by 99%ilers.",
                        f"Train your timing with MathonGo Quizrr (code {code}) and {site}.",
                    ],
                    voiceover=(
                        "Ever finished a JEE paper only to discover six easy questions at the end you "
                        "never even read? That is a pacing problem, not a knowledge problem. Here is the "
                        f"three-hour time split to rehearse on Quizrr along with {site}."
                    ),
                    layout="title",
                ),
                Slide(
                    chapter="45-60-75 Minute Split",
                    badge="THE PROVEN PACING RULE",
                    headline="45 Min Chemistry • 60 Min Physics • 75 Min Maths",
                    bullets=[
                        "Start with Chemistry to bank fast marks and build early momentum.",
                        "Move to Physics for steady formula-based scoring in the middle hour.",
                        "Reserve 75 full minutes for lengthy JEE Mains Maths calculations.",
                    ],
                    voiceover=(
                        "Cap Chemistry at forty-five minutes for fast momentum, spend sixty minutes on "
                        "Physics for clean formula scoring, and keep seventy-five full minutes for "
                        "lengthy JEE Maths calculations so you never panic near the bell."
                    ),
                ),
                Slide(
                    chapter="The 2-Minute Ego Rule",
                    badge="STOP TIME TRAPS EARLY",
                    headline="Never Fight One Question for 6 Minutes",
                    bullets=[
                        "If no clear path appears in 90 seconds, mark for review and move on.",
                        "Complete Round 1 across all easy questions before touching tough numericals.",
                        "Quizrr's per-question timer report pinpoints every single time trap.",
                    ],
                    voiceover=(
                        "Follow the two-minute ego rule: if a question stalls at ninety seconds, mark it "
                        "for review and move ahead. Afterward, inspect Quizrr's per-question timer chart "
                        "to eliminate time sinks before exam day."
                    ),
                ),
                _coupon_steps_slide(code, site),
                _cta_slide(code, site),
            ],
        ),
        (
            "cut_negative_marking",
            "MathonGo Test Series Coupon Code",
            f"MathonGo Test Series Coupon Code {code} | Verified MathonGo Discount Offer 2027",
            "FIX NEGATIVE MARKING",
            "88%+ ACCURACY",
            f"Stop losing 30+ marks to careless guesses in JEE Mains. Improve accuracy with MathonGo Quizrr analytics (code {code}) and {site}.",
            [
                Slide(
                    chapter="MathonGo JEE Main Test Series Coupon Intro",
                    badge="ACCURACY MASTERCLASS",
                    headline="Why Negative Marking Silently Kills Ranks",
                    bullets=[
                        "10 wrong answers cost -10 directly plus 40 missed positive marks.",
                        "Raising accuracy from 70% to 88% jumps your percentile faster than new chapters.",
                        f"Fix accuracy systematically with Quizrr (code {code}) and {site}.",
                    ],
                    voiceover=(
                        "Ten careless wrong answers in JEE Mains do not just subtract ten marks—they cost "
                        "fifty potential marks and thousands of ranks. Here is how to raise your accuracy "
                        f"above eighty-five percent using MathonGo Quizrr and {site}."
                    ),
                    layout="title",
                ),
                Slide(
                    chapter="Identify Guess Patterns",
                    badge="AUDIT YOUR ATTEMPTS",
                    headline="Track Wild Guesses vs Educated Eliminations",
                    bullets=[
                        "Only attempt MCQs when you can eliminate at least two wrong options cleanly.",
                        "Double-check signs, units, and integer rounding before clicking Save & Next.",
                        "Quizrr tracks your accuracy separately for Physics, Chemistry, and Maths.",
                    ],
                    voiceover=(
                        "Separate blind guesses from clean eliminations. On numerical questions, verify "
                        "units and signs before locking your answer. Quizrr breaks down accuracy per "
                        "subject so you instantly spot where negative marks leak."
                    ),
                ),
                Slide(
                    chapter="Build an Error Notebook",
                    badge="THE TOPPER HABIT",
                    headline="Review Your Mistake Book Before Every Mock",
                    bullets=[
                        "Write one-line takeaways for every repeated mistake after each test.",
                        "Read the last 2 pages of your mistake notebook 30 minutes before a mock.",
                        f"Use {site} alongside Quizrr to monitor your accuracy curve weekly.",
                    ],
                    voiceover=(
                        "Keep a slim mistake notebook with one-line rules from each test. Reading the "
                        "last two pages thirty minutes before your next Quizrr mock stops repeated "
                        f"silly traps, while {site} keeps your mock workflow organized."
                    ),
                ),
                _coupon_steps_slide(code, site),
                _cta_slide(code, site),
            ],
        ),
        (
            "chapter_vs_full_mocks",
            "MathonGo Discount Code",
            f"MathonGo Discount Code {code} | Best MathonGo Quizrr Offer & Referral Code",
            "CHAPTER vs FULL MOCKS",
            "MOCK ROADMAP",
            f"Not sure whether to take chapter tests or full-syllabus mocks right now? Follow this phased JEE roadmap with {site} and MathonGo code {code}.",
            [
                Slide(
                    chapter="MathonGo Test Series Discount Code Intro",
                    badge="JEE TESTING ROADMAP",
                    headline="Chapter Tests vs Full Mocks: What to Take Now",
                    bullets=[
                        "Waiting for 100% syllabus completion is the #1 mock test mistake.",
                        "Use a phased schedule: Chapter Tests, then Part Tests, then Full Mocks.",
                        f"Plan your schedule with {site} and save on Quizrr using code {code}.",
                    ],
                    voiceover=(
                        "One of the most common JEE questions is whether to finish the whole syllabus "
                        "before taking full mocks. The short answer is no. Here is the exact phased "
                        f"testing roadmap to follow on MathonGo Quizrr with {site}."
                    ),
                    layout="title",
                ),
                Slide(
                    chapter="Phase 1: Chapter & Part Tests",
                    badge="UNDER 65% SYLLABUS DONE",
                    headline="Lock In Every Chapter as Soon as You Finish It",
                    bullets=[
                        "Take a 60-minute timed chapter test right after completing a topic.",
                        "Use part-syllabus tests every 2 weeks to combine 4–5 chapters together.",
                        "Quizrr bundles chapter, part, and full tests in one organized dashboard.",
                    ],
                    voiceover=(
                        "If you are under sixty-five percent syllabus completion, take a sixty-minute "
                        "chapter test right after each topic and add a part-syllabus test every two "
                        "weeks inside Quizrr's structured test planner."
                    ),
                ),
                Slide(
                    chapter="Phase 2: Full-Syllabus Mocks",
                    badge="65%+ SYLLABUS DONE",
                    headline="Switch to Weekly Full 3-Hour Mocks Immediately",
                    bullets=[
                        "Start full mocks once you hit 65–70% syllabus—never wait for perfection.",
                        "Attempt recent JEE previous year papers as timed CBT mocks on Quizrr.",
                        f"Check {site} for mock utilities and score benchmarks.",
                    ],
                    voiceover=(
                        "The moment you cross sixty-five percent coverage, start weekly three-hour full "
                        "mocks mixing predicted papers with previous year shifts, and pair your score "
                        f"tracking with {site}."
                    ),
                ),
                _coupon_steps_slide(code, site),
                _cta_slide(code, site),
            ],
        ),
        (
            "droppers_recovery_plan",
            "MathonGo Referral Code",
            f"MathonGo Referral Code {code} | MathonGo JEE Dropper & Class 12 Coupon Code",
            "DROPPER 99%ILE PLAN",
            "DROPPER ROADMAP",
            f"A focused JEE dropper mock-test strategy to fix past attempt mistakes using MathonGo Quizrr (code {code}) and {site}.",
            [
                Slide(
                    chapter="MathonGo Referral Code 2027 Intro",
                    badge="DROPPER COMEBACK GUIDE",
                    headline="How Droppers Turn One Year Into 99+ Percentile",
                    bullets=[
                        "Droppers don't need passive lectures—they need rapid timed testing loops.",
                        "Pair weekly CBT mocks with targeted revision of weak chapters.",
                        f"Get started on {site} and save on Quizrr with referral code {code}.",
                    ],
                    voiceover=(
                        "If you are taking a drop year for JEE, your biggest advantage is already having "
                        "seen the syllabus once. The fastest way to jump from eighty-five to ninety-nine "
                        f"percentile is aggressive timed testing on Quizrr paired with {site}."
                    ),
                    layout="title",
                ),
                Slide(
                    chapter="Audit Your Previous Attempt",
                    badge="DIAGNOSE FIRST",
                    headline="Fix Why Marks Dropped Last Year",
                    bullets=[
                        "Identify whether speed, silly errors, or incomplete chapters hurt your score.",
                        "Use Quizrr chapter tests on weekends to verify every revised unit.",
                        "Avoid endlessly re-watching full 2-hour theory videos on known topics.",
                    ],
                    voiceover=(
                        "Start by auditing what actually cost you marks in your previous attempt—was it "
                        "slow Maths, weak Organic Chemistry, or exam pressure? Test each revised chapter "
                        "immediately on Quizrr instead of re-watching old lectures."
                    ),
                ),
                Slide(
                    chapter="Two-Mock Weekly Cadence",
                    badge="MOMENTUM SYSTEM",
                    headline="Build Stamina Before January Attempt",
                    bullets=[
                        "Run one part-test mid-week and one full-syllabus mock every Sunday.",
                        "Log every weak concept into a rapid Sunday evening revision sprint.",
                        f"Use {site} to track weekly score gains and keep code {code} handy.",
                    ],
                    voiceover=(
                        "Lock in a two-test weekly rhythm—one part test mid-week and one full mock on "
                        f"Sunday. Review errors the same evening and track your upward trend on {site}."
                    ),
                ),
                _coupon_steps_slide(code, site),
                _cta_slide(code, site),
            ],
        ),
        (
            "jee_advanced_quizrr_bridge",
            "MathonGo JEE Advanced Coupon Code",
            f"MathonGo JEE Advanced Coupon Code {code} | Quizrr Test Series Maximum Discount",
            "JEE ADVANCED TEST SERIES",
            "ADVANCED PREP",
            f"How to transition from JEE Mains to JEE Advanced multi-concept testing on MathonGo Quizrr using coupon code {code} and {site}.",
            [
                Slide(
                    chapter="MathonGo JEE Advanced Coupon Code Intro",
                    badge="IIT JEE ADVANCED STRATEGY",
                    headline="Bridge the Gap From JEE Mains to Advanced",
                    bullets=[
                        "JEE Advanced rewards multi-concept depth and partial-marking awareness.",
                        "Train for Paper 1 + Paper 2 stamina in a single 6-hour simulation day.",
                        f"Explore mock utilities at {site} and unlock Quizrr with code {code}.",
                    ],
                    voiceover=(
                        "Preparing for JEE Advanced requires a completely different mindset from JEE Mains. "
                        "Instead of rushing seventy-five questions, you need multi-concept stamina and "
                        f"smart question selection—here is how Quizrr and {site} help you train."
                    ),
                    layout="title",
                ),
                Slide(
                    chapter="Master Multiple-Correct & Matrix Types",
                    badge="PATTERN MASTERY",
                    headline="Avoid Negative Marks in Partial-Marking Sets",
                    bullets=[
                        "Learn when to take +1/+2 partial credit instead of risking -2 on uncertain options.",
                        "Practice paragraph, integer, and matrix-match formats under strict timers.",
                        "Quizrr Advanced mocks mirror real IIT paper-2 fatigue accurately.",
                    ],
                    voiceover=(
                        "In multiple-correct questions, knowing when to stop at two confident options "
                        "protects your rank. Quizrr's JEE Advanced mocks simulate both Paper 1 and Paper 2 "
                        "so six-hour exam fatigue never catches you off guard."
                    ),
                ),
                Slide(
                    chapter="Deep Solution Review",
                    badge="QUALITY OVER QUANTITY",
                    headline="Spend 3 Hours Analyzing Every 6-Hour Mock",
                    bullets=[
                        "Re-solve missed multi-concept problems without peeking at solutions first.",
                        "Note cross-topic links like Electrostatics mixed with Rotational Mechanics.",
                        f"Combine {site} planning tools with Quizrr analytics for steady rank jumps.",
                    ],
                    voiceover=(
                        "Spend at least three hours dissecting each Advanced mock—re-attempt missed "
                        "problems untimed before reading solutions, and pair your progress tracking "
                        f"with {site}."
                    ),
                ),
                _coupon_steps_slide(code, site),
                _cta_slide(code, site),
            ],
        ),
        (
            "bitsat_speed_accuracy_guide",
            "MathonGo BITSAT Coupon Code",
            f"MathonGo BITSAT Test Series Coupon Code {code} | Quizrr BITSAT Discount Offer",
            "BITSAT 300+ STRATEGY",
            "BITSAT 300+ PLAN",
            f"Crack BITSAT 300+ score with 130-question speed drills, bonus-question strategy, MathonGo Quizrr (code {code}), and {site}.",
            [
                Slide(
                    chapter="MathonGo BITSAT Test Series Coupon Intro",
                    badge="BITSAT SPEED & ACCURACY",
                    headline="How to Score 300+ in BITSAT With Timed Mocks",
                    bullets=[
                        "130 questions in 180 minutes demands ~80 seconds per question.",
                        "English Proficiency & Logical Reasoning are free marks if practiced timed.",
                        f"Get BITSAT mock prep via {site} and save on Quizrr using code {code}.",
                    ],
                    voiceover=(
                        "BITSAT is a pure speed-and-accuracy sprint—one hundred and thirty questions in "
                        "three hours, plus twelve bonus questions if you finish early. Here is how to "
                        f"train for 300-plus on Quizrr along with {site}."
                    ),
                    layout="title",
                ),
                Slide(
                    chapter="Bank English & Logical Reasoning First",
                    badge="EASY 90 MARKS",
                    headline="Don't Ignore the 30 Non-PCM Questions",
                    bullets=[
                        "30 questions in English and LR carry 90 full marks with minimal calculation.",
                        "Practicing 10+ full BITSAT CBT tests builds instant pattern recognition.",
                        "Quizrr includes dedicated BITSAT full mocks with realistic screen layout.",
                    ],
                    voiceover=(
                        "Thirty questions in English and Logical Reasoning give ninety marks in under "
                        "twenty-five minutes if you practice them consistently inside Quizrr's BITSAT "
                        "mock interface."
                    ),
                ),
                Slide(
                    chapter="When to Unlock the 12 Bonus Questions",
                    badge="BONUS SECTION RULE",
                    headline="Aim for 115+ Solid Attempts Before Guessing",
                    bullets=[
                        "Never blindly guess 25 questions just to open the 12 bonus problems.",
                        "Only go for bonus questions when fewer than 8–10 guesses are needed.",
                        f"Track your BITSAT attempt ratio alongside JEE prep at {site}.",
                    ],
                    voiceover=(
                        "Only push for the twelve bonus questions when your genuine attempts already "
                        "cross one hundred and fifteen—otherwise blind negative marks erase the bonus "
                        f"gain. Use {site} and Quizrr mocks to test your exact cutoff."
                    ),
                ),
                _coupon_steps_slide(code, site),
                _cta_slide(code, site),
            ],
        ),
        (
            "neet_ncert_mock_strategy",
            "MathonGo NEET Coupon Code",
            f"MathonGo NEET Test Series Coupon Code {code} | Quizrr NEET Discount Code 2027",
            "NEET 650+ MOCK GUIDE",
            "NEET 650+ GUIDE",
            f"Boost your NEET UG score past 650 using NCERT-focused test analysis, MathonGo Quizrr coupon code {code}, and {site}.",
            [
                Slide(
                    chapter="MathonGo NEET Test Series Coupon Intro",
                    badge="NEET UG SCORE BOOSTER",
                    headline="How High-Frequency Mocks Push NEET Past 650",
                    bullets=[
                        "Biology speed determines how much calm time remains for Physics numericals.",
                        "Every mock must expose missed NCERT lines, tables, and diagrams.",
                        f"Check {site} and apply code {code} for MathonGo Quizrr discounts.",
                    ],
                    voiceover=(
                        "In NEET UG, clearing six hundred and fifty comes down to finishing Biology "
                        "accurately in under fifty minutes so Physics and Chemistry never feel rushed. "
                        f"Let's look at how Quizrr mocks and {site} sharpen that speed."
                    ),
                    layout="title",
                ),
                Slide(
                    chapter="45-Minute Biology Precision",
                    badge="SPEED + NCERT RECALL",
                    headline="Treat Every Wrong Bio Question as an NCERT Highlight",
                    bullets=[
                        "Highlight the exact NCERT paragraph behind every assertion-reason mistake.",
                        "Review statement-based questions weekly so wording traps never fool you.",
                        "Timed chapter tests lock in Genetics, Ecology, and Human Physiology.",
                    ],
                    voiceover=(
                        "Whenever you miss a Biology statement or assertion-reason question in a mock, "
                        "immediately highlight that exact line in your NCERT textbook so you never miss "
                        "the same concept twice."
                    ),
                ),
                Slide(
                    chapter="Physics Formula & Calculation Drill",
                    badge="PREVENT TIME CRUNCH",
                    headline="Leave 70 Clean Minutes for NEET Physics",
                    bullets=[
                        "Practice fast decimal approximations to avoid silly arithmetic slips.",
                        "Track Physics vs Chemistry time splits across weekly full-syllabus tests.",
                        f"Visit {site} for study utilities and grab Quizrr at a discount with {code}.",
                    ],
                    voiceover=(
                        "Keep seventy clean minutes for Physics calculations and track your subject-wise "
                        f"speed after every full mock. Head to {site} and use code {code} to enroll."
                    ),
                ),
                _coupon_steps_slide(code, site),
                _cta_slide(code, site),
            ],
        ),
        (
            "pyq_vs_predicted_mocks",
            "MathonGo Promo Code",
            f"MathonGo Promo Code {code} | Verified Working MathonGo Quizrr Coupon Code 2027",
            "PYQs vs QUIZRR MOCKS",
            "PYQs + MOCKS",
            f"Should you solve previous year papers as mocks or take predicted Quizrr papers? Balance both using {site} and promo code {code}.",
            [
                Slide(
                    chapter="MathonGo Promo Code 2027 Intro",
                    badge="SMART TEST MIX",
                    headline="PYQ Papers vs Predicted Mocks: The Ideal 50-50 Mix",
                    bullets=[
                        "PYQs calibrate your baseline to real NTA difficulty and trap styles.",
                        "Predicted mocks stop score inflation from questions you already saw in class.",
                        f"Balance both cleanly with {site} and MathonGo promo code {code}.",
                    ],
                    voiceover=(
                        "Students often ask whether previous year papers are enough or if they need a "
                        "predicted test series too. The truth is you need both—here is the ideal fifty-fifty "
                        f"mix using Quizrr and {site}."
                    ),
                    layout="title",
                ),
                Slide(
                    chapter="Why PYQs Alone Can Mislead You",
                    badge="THE FAMILIARITY BIAS",
                    headline="Seen-Before Questions Inflate Your Practice Score",
                    bullets=[
                        "Coaching sheets already reuse famous 2022–2025 PYQs in homework.",
                        "Scoring 190 on familiar PYQs can hide weak unseen problem-solving speed.",
                        "Fresh Quizrr mocks test true exam-hall adaptability under pressure.",
                    ],
                    voiceover=(
                        "Because most coaching modules already include famous previous year questions, "
                        "taking only PYQs can inflate your confidence. Fresh predicted mocks on Quizrr "
                        "force your brain to solve genuinely unseen twists on the clock."
                    ),
                ),
                Slide(
                    chapter="The Winning Alternating Schedule",
                    badge="WEEKLY ROUTINE",
                    headline="Alternate Recent NTA Shifts With Fresh Quizrr Papers",
                    bullets=[
                        "Week A: Attempt a recent January/April NTA shift in real CBT mode.",
                        "Week B: Attempt a brand-new Quizrr full test and compare percentile.",
                        f"Bookmark {site} for mock prep tools and use code {code} on Quizrr.",
                    ],
                    voiceover=(
                        "Alternate one recent NTA shift paper with one fresh Quizrr predicted paper "
                        f"every week. Pair that rhythm with {site} to see your true percentile range."
                    ),
                ),
                _coupon_steps_slide(code, site),
                _cta_slide(code, site),
            ],
        ),
        (
            "last_60_days_revision_sprint",
            "Best MathonGo Coupon Code",
            f"Best MathonGo Coupon Code {code} | MathonGo Test Series Latest Discount Code",
            "60-DAY REVISION SPRINT",
            "60-DAY SPRINT",
            f"Final 60-day JEE revision & mock test sprint plan using MathonGo Quizrr (discount code {code}) and {site}.",
            [
                Slide(
                    chapter="Best MathonGo Discount Coupon Code Intro",
                    badge="FINAL 60-DAY COUNTDOWN",
                    headline="The Final 60-Day JEE Revision & Mock Blueprint",
                    bullets=[
                        "Shift from learning brand-new low-weightage topics to high-yield mastery.",
                        "Combine rapid formula recall with 12–15 timed full-syllabus mocks.",
                        f"Use {site} and MathonGo discount code {code} to power your final stretch.",
                    ],
                    voiceover=(
                        "With sixty days left for your target exam, random studying is the biggest "
                        "rank killer. Here is a structured mock-and-revision sprint using MathonGo Quizrr "
                        f"and {site} to lock in your peak score."
                    ),
                    layout="title",
                ),
                Slide(
                    chapter="Days 1–30: Fix High-Weightage Leaks",
                    badge="FIRST 30 DAYS",
                    headline="2 Full Mocks/Week + Targeted Chapter Tests",
                    bullets=[
                        "Take full CBT mocks every Wednesday and Sunday morning.",
                        "Spend Thursday and Monday patching the top 3 weakest chapters found.",
                        "Use Quizrr chapter analytics to skip already-mastered topics.",
                    ],
                    voiceover=(
                        "For the first thirty days, take two full mocks every week and dedicate the "
                        "following days solely to fixing your top three leaking high-weightage chapters."
                    ),
                ),
                Slide(
                    chapter="Days 31–60: Peak Exam Rhythm",
                    badge="FINAL 30 DAYS",
                    headline="Simulate Exact Exam Slots & Rapid Formula Loops",
                    bullets=[
                        "Test strictly at 9 AM or 3 PM so your biological clock peaks on time.",
                        "Revise short notes and error logs nightly for 45 minutes.",
                        f"Visit {site} and apply code {code} to join Quizrr before slots fill.",
                    ],
                    voiceover=(
                        "In the final thirty days, write mocks strictly in the real nine AM or three PM "
                        f"exam slots, revise short notes nightly, and check {site} with coupon code {code}."
                    ),
                ),
                _coupon_steps_slide(code, site),
                _cta_slide(code, site),
            ],
        ),
    ]

    scripts: List[LongVideoScript] = []
    for slug, primary_keyword, title, t_top, t_main, desc_intro, slides in topics:
        scripts.append(
            LongVideoScript(
                slug=slug,
                primary_keyword=primary_keyword,
                title=title[:100],
                thumb_top=t_top,
                thumb_main=t_main,
                description_intro=desc_intro,
                tags=base_tags,
                slides=slides,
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
        # Split UTC day into morning (<10:00 UTC) and evening (>=10:00 UTC) slots for 2 uploads/day.
        slot = 0 if now.hour < 10 else 1
        base_slot = (now.timetuple().tm_yday * 2) + slot
        effective_index = (base_slot * 4) + offset
    else:
        effective_index = day_index + offset

    creative = THUMBNAIL_CREATIVES[effective_index % len(THUMBNAIL_CREATIVES)]
    script = replace(scripts[effective_index % len(scripts)], creative_style=creative)
    theme = THEMES[effective_index % len(THEMES)]
    return script, theme
