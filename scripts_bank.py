"""Rotating long-format (16:9, ~2-3 min) YouTube video scripts for MathonGo coupon MG27P89 & pdftocbt.in."""

from __future__ import annotations

import datetime
import os
from dataclasses import dataclass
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
        # Multi-word tags count quotes + comma in YouTube's 500-char tag budget.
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
    return os.getenv("PROMO_WEBSITE", "pdftocbt.in").strip()


def get_website_url() -> str:
    site = get_website()
    if site.startswith("http://") or site.startswith("https://"):
        return site
    return f"https://{site}"


def _coupon_steps_slide(code: str, site: str) -> Slide:
    return Slide(
        chapter=f"How to Apply MathonGo Code {code}",
        badge="STEP-BY-STEP DISCOUNT GUIDE",
        headline=f"Save Instantly With Code {code}",
        bullets=[
            f"Visit {site} to access JEE mock tools and the direct Quizrr test series link.",
            "Choose your JEE Mains or Advanced Quizrr Test Series batch on MathonGo.",
            f"Enter coupon code {code} in the referral/coupon box at checkout to unlock the discount.",
        ],
        voiceover=(
            f"Here is how to claim your discount in under a minute. First, head over to {site} "
            f"for free JEE mock utilities and the direct MathonGo Quizrr link. Pick the test series "
            f"batch that matches your target attempt, and enter coupon code {code} at checkout to get "
            "an instant price drop."
        ),
        layout="content",
    )


def _cta_slide(code: str, site: str) -> Slide:
    return Slide(
        chapter=f"Quizrr Discount Checklist & {site}",
        badge="START PRACTICING SMARTER",
        headline=f"Use Code: {code}",
        bullets=[
            f"Website: {site}",
            f"MathonGo Quizrr Coupon Code: {code}",
            "Bookmark the description link and start your next timed mock this week.",
        ],
        voiceover=(
            f"To wrap up, check out {site} using the link in the description, and whenever you enroll "
            f"in the MathonGo Quizrr Test Series, apply coupon code {code} for the maximum available "
            "discount. Subscribe for daily JEE mock strategies, and all the best for your exam!"
        ),
        layout="cta",
    )


def build_long_scripts(coupon: str | None = None, website: str | None = None) -> List[LongVideoScript]:
    code = coupon or get_coupon_code()
    site = website or get_website()

    base_tags = trim_tags_to_limit(
        [
            "MathonGo coupon code",
            "MathonGo coupon code 2027",
            "MathonGo test series discount code",
            "MathonGo Quizrr Pass coupon code",
            "MathonGo referral code",
            "MathonGo promo code 2027",
            "mathnogo coupons",
            "mathango coupon",
            "mathnogo discount",
            "mathon go test series coupon",
            "JEE Main test series coupon",
            "MathonGo BITSAT NEET coupon",
            site,
            code,
            f"MathonGo coupon code {code}",
        ]
    )

    topics = [
        (
            "complete_quizrr_review",
            "MathonGo Coupon Code 2027",
            f"MathonGo Coupon Code 2027 | Use Code {code} | {site}",
            "MATHONGO COUPON 2027",
            f"CODE: {code}",
            f"Complete breakdown of the MathonGo Quizrr JEE Test Series, how to pair it with {site}, and how to apply coupon code {code} for an instant discount.",
            [
                Slide(
                    chapter="MathonGo Coupon Code 2027 Intro",
                    badge="JEE MOCK TEST MASTERCLASS",
                    headline="Why Mock Tests Decide Your JEE Percentile",
                    bullets=[
                        "Syllabus coverage alone rarely crosses 98 percentile without timed practice.",
                        f"Today: Why MathonGo Quizrr works + free JEE tools on {site}.",
                        f"Plus step-by-step guide to save with coupon code {code}.",
                    ],
                    voiceover=(
                        "Welcome back! If you are preparing for JEE Mains, you already know that reading notes "
                        "and solving untimed questions is only half the battle. In the next two minutes, we will "
                        f"cover why MathonGo's Quizrr test series stands out, how to combine it with {site}, "
                        f"and how to apply coupon code {code} to save instantly."
                    ),
                    layout="title",
                ),
                Slide(
                    chapter="Why Relevance Matters",
                    badge="PROBLEM WITH GENERIC MOCKS",
                    headline="Avoid Outdated or Overly Tough Test Series",
                    bullets=[
                        "Many coaching tests reuse 5-year-old patterns that don't match NTA shifts.",
                        "Overly difficult mocks trigger panic; overly easy mocks create false confidence.",
                        "Quizrr is calibrated around recent JEE Mains weightage and lengthy Maths trends.",
                    ],
                    voiceover=(
                        "The biggest trap students fall into is picking a random test series. Overly tough "
                        "coaching papers kill your confidence before exam day, while overly easy papers hide "
                        "your weak spots. MathonGo Quizrr stays closely aligned with recent NTA JEE Mains "
                        "difficulty, including realistic Physics, NCERT-driven Chemistry, and lengthy Maths."
                    ),
                ),
                Slide(
                    chapter="Deep Post-Test Analytics",
                    badge="DATA-DRIVEN IMPROVEMENT",
                    headline="Turn Every 3-Hour Mock Into +20 Marks",
                    bullets=[
                        "Question-by-question time tracking reveals hidden time-sinks immediately.",
                        "Chapter-wise accuracy charts show exactly which topics need revision.",
                        "Compare your attempt strategy against top percentile benchmarks.",
                    ],
                    voiceover=(
                        "What really separates Quizrr from a plain PDF paper is the analytics dashboard. "
                        "After every mock, you see exactly how many minutes you spent per question, which "
                        "chapters caused negative marks, and how many easy questions you left unattempted."
                    ),
                ),
                Slide(
                    chapter=f"Using {site}",
                    badge=f"FREE JEE UTILITY • {site.upper()}",
                    headline=f"Pair Your Mocks With {site}",
                    bullets=[
                        f"Visit {site} for quick JEE mock analysis and score-to-percentile planning.",
                        "Track your weekly progress across full-length and chapter-wise tests.",
                        f"Get direct verified access to Quizrr plus coupon code {code}.",
                    ],
                    voiceover=(
                        f"To get even more out of your mock tests, check out {site}. It is built specifically "
                        "for JEE aspirants to help you plan your mock targets, analyze scores, and keep your "
                        f"preparation structured alongside your Quizrr test series."
                    ),
                ),
                _coupon_steps_slide(code, site),
                _cta_slide(code, site),
            ],
        ),
        (
            "90_to_99_percentile_blueprint",
            "MathonGo Test Series Coupon Code",
            f"MathonGo Test Series Coupon Code | Code {code} | {site}",
            "90 → 99 %ILE BLUEPRINT",
            "SAVE ON QUIZRR",
            f"A practical 4-step mock test analysis framework to push your JEE Mains score past 99 percentile using MathonGo Quizrr (code {code}) and {site}.",
            [
                Slide(
                    chapter="MathonGo Test Series Coupon Code Intro",
                    badge="JEE PERCENTILE BLUEPRINT",
                    headline="How to Jump From 90 to 99 Percentile",
                    bullets=[
                        "Most students stay stuck at 110–130 marks despite studying 10 hours a day.",
                        "The gap between 90 and 99 percentile is usually strategy, not syllabus.",
                        f"Learn the exact mock-review loop with {site} and code {code}.",
                    ],
                    voiceover=(
                        "Stuck around 110 to 130 marks in JEE mocks even after studying all day? You are not "
                        "alone. Jumping from 90 to 99 percentile rarely requires learning obscure chapters—it "
                        f"comes from fixing how you attempt and review every mock. Let's break it down with {site}."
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
                        "Right after finishing a mock, spend ninety minutes sorting every wrong and skipped "
                        "question into three buckets: silly slips, forgotten formulas, and genuine concept gaps. "
                        "Just eliminating Bucket 1 errors typically adds twenty to twenty-five marks within three mocks."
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
                        "Next, use Quizrr's chapter-wise accuracy report to spot high-weightage chapters where "
                        "your accuracy is below seventy percent. Re-test those chapters immediately, and use "
                        f"{site} to see how each ten-mark improvement shifts your expected JEE percentile."
                    ),
                ),
                Slide(
                    chapter="Locking Exam Temperament",
                    badge="STEP 3 • EXAM SIMULATION",
                    headline="Rehearse the Exact 9 AM & 3 PM Slots",
                    bullets=[
                        "Take at least one full-length CBT mock per week in real exam hours.",
                        "Practice the two-round paper attempt rule so lengthy Maths never traps you.",
                        "Consistency across 15+ full mocks removes exam-day anxiety.",
                    ],
                    voiceover=(
                        "Finally, take your full-length mocks in the exact nine AM or three PM JEE slot on a "
                        "computer screen. When you have already completed fifteen full CBT mocks on Quizrr, "
                        "the real NTA exam feels like just another routine practice test."
                    ),
                ),
                _coupon_steps_slide(code, site),
                _cta_slide(code, site),
            ],
        ),
        (
            "3_hour_time_management",
            "MathonGo Quizrr Pass Coupon Code",
            f"MathonGo Quizrr Pass Coupon Code | Apply {code} | {site}",
            "3-HOUR JEE TIME SPLIT",
            "45-60-75 MIN",
            f"Master the 45-60-75 minute JEE Mains exam split, practice it on MathonGo Quizrr with code {code}, and track your mock benchmarks on {site}.",
            [
                Slide(
                    chapter="MathonGo Quizrr Pass Coupon Code Intro",
                    badge="EXAM DAY STRATEGY",
                    headline="Master the 3-Hour JEE Mains Clock",
                    bullets=[
                        "Poor time pacing leaves 5 to 8 easy questions completely unread.",
                        "Learn the proven 45–60–75 minute subject split used by 99%ilers.",
                        f"Train your timing with MathonGo Quizrr (code {code}) and {site}.",
                    ],
                    voiceover=(
                        "Have you ever finished a JEE mock only to realize there were six easy questions at the "
                        "end you never even saw? That is a pacing problem, not a knowledge problem. Here is the "
                        f"exact three-hour time split to practice on MathonGo Quizrr alongside {site}."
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
                        "Save 75 full minutes for lengthy JEE Mains Maths calculations.",
                    ],
                    voiceover=(
                        "Start with Chemistry and cap it at forty-five minutes to build fast momentum. Spend the "
                        "next sixty minutes on Physics, keeping an eye on direct formula applications. That leaves "
                        "a full seventy-five minutes for JEE Mains Maths so you never rush lengthy algebra or calculus."
                    ),
                ),
                Slide(
                    chapter="The 2-Minute Ego Rule",
                    badge="STOP TIME TRAPS EARLY",
                    headline="Never Fight One Question for 6 Minutes",
                    bullets=[
                        "If no clear path appears in 90 seconds, mark for review and move on.",
                        "Complete Round 1 across all easy questions before touching tough numericals.",
                        "Quizrr's per-question timer report shows exactly where your ego cost you marks.",
                    ],
                    voiceover=(
                        "Follow the two-minute ego rule: if you cannot see a clean path within ninety seconds, "
                        "mark the question for review and move forward. Afterward, check Quizrr's per-question "
                        "time breakdown to catch every single time trap."
                    ),
                ),
                Slide(
                    chapter=f"Track Progress on {site}",
                    badge=f"SMART TRACKING • {site.upper()}",
                    headline=f"Benchmark Your Score Growth at {site}",
                    bullets=[
                        f"Head to {site} to explore JEE mock tools and score insights.",
                        "Log your subject-wise scores after every weekly full test.",
                        f"Enroll in MathonGo Quizrr using code {code} to start timed CBT mocks today.",
                    ],
                    voiceover=(
                        f"Pair your weekly mocks with {site} to track how your subject-wise timing and total "
                        f"marks improve over time, and use coupon code {code} when joining MathonGo Quizrr."
                    ),
                ),
                _coupon_steps_slide(code, site),
                _cta_slide(code, site),
            ],
        ),
        (
            "cut_negative_marking",
            "MathonGo JEE Main Test Series Coupon",
            f"MathonGo JEE Main Test Series Coupon | Code {code} | {site}",
            "FIX NEGATIVE MARKING",
            "88%+ ACCURACY",
            f"Stop losing 30 to 40 marks to careless guesses in JEE Mains. Use accuracy tracking on MathonGo Quizrr (code {code}) and {site}.",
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
                        "Ten careless wrong answers in JEE Mains do not just subtract ten marks—they cost you "
                        "fifty potential marks and thousands of ranks. Today we will look at how to push your "
                        f"accuracy above eighty-five percent using MathonGo Quizrr and {site}."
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
                        "Quizrr highlights your accuracy separately for Physics, Chemistry, and Maths.",
                    ],
                    voiceover=(
                        "Start separating blind guesses from genuine eliminations. On numerical questions, always "
                        "verify units and sign conventions before locking your answer. Quizrr's subject-wise "
                        "accuracy chart immediately shows which subject is draining your score."
                    ),
                ),
                Slide(
                    chapter="Build an Error Notebook",
                    badge="THE TOPPER HABIT",
                    headline="Review Your Mistake Book Before Every Mock",
                    bullets=[
                        "Write one-line takeaways for every repeated mistake after each test.",
                        "Read the last 2 pages of your mistake notebook 30 minutes before your next mock.",
                        f"Use {site} alongside Quizrr to monitor your accuracy curve every week.",
                    ],
                    voiceover=(
                        "Keep a slim mistake notebook with one-line lessons from every mock test. Reading just "
                        "the last two pages thirty minutes before your next Quizrr mock prevents repeating the "
                        f"exact same traps, and {site} helps you keep your target score front and center."
                    ),
                ),
                _coupon_steps_slide(code, site),
                _cta_slide(code, site),
            ],
        ),
        (
            "chapter_vs_full_mocks",
            "MathonGo BITSAT & NEET Coupon Code",
            f"MathonGo BITSAT & NEET Coupon Code | Use {code} | {site}",
            "CHAPTER vs FULL MOCKS",
            "MOCK ROADMAP",
            f"Not sure whether to take chapter-wise tests or full-syllabus mocks right now? Follow this practical JEE testing roadmap with {site} and code {code}.",
            [
                Slide(
                    chapter="MathonGo BITSAT & NEET Coupon Code Intro",
                    badge="JEE TESTING ROADMAP",
                    headline="Chapter Tests vs Full Mocks: What to Take Now",
                    bullets=[
                        "Waiting for 100% syllabus completion is the #1 mock test mistake.",
                        "Use a phased schedule: Chapter Tests → Part Tests → Full Mocks.",
                        f"Plan your schedule with {site} and save on Quizrr using code {code}.",
                    ],
                    voiceover=(
                        "One of the most common JEE questions is: should I finish my whole syllabus before taking "
                        "full mocks? The short answer is no. Here is the exact phased testing roadmap to follow "
                        f"on MathonGo Quizrr along with {site}."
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
                        "If you have completed under sixty-five percent of your syllabus, take a sixty-minute "
                        "chapter test right after finishing each chapter, and add a part-syllabus test every "
                        "two weeks. Quizrr includes all three tiers inside one clean platform."
                    ),
                ),
                Slide(
                    chapter="Phase 2: Full-Syllabus Mocks",
                    badge="65%+ SYLLABUS DONE",
                    headline="Switch to Weekly Full 3-Hour Mocks Immediately",
                    bullets=[
                        "Start full mocks once you hit 65–70% syllabus—never wait for perfection.",
                        "Attempt recent JEE previous year papers as timed CBT mocks on Quizrr.",
                        f"Check {site} for JEE mock utilities and score benchmarks.",
                    ],
                    voiceover=(
                        "The moment you cross sixty-five percent syllabus coverage, start taking at least one "
                        "full three-hour mock every week, mixing predicted papers with previous year shifts. "
                        f"Pair that with {site} to track your percentile trajectory week by week."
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
) -> tuple[LongVideoScript, Theme]:
    scripts = build_long_scripts(coupon=coupon, website=website)
    if day_index is None:
        now = datetime.datetime.now(datetime.timezone.utc)
        # Split UTC day into morning (<10:00 UTC) and evening (>=10:00 UTC) slots for 2 uploads/day.
        slot = 0 if now.hour < 10 else 1
        day_index = (now.timetuple().tm_yday * 2) + slot
    return scripts[day_index % len(scripts)], THEMES[day_index % len(THEMES)]
