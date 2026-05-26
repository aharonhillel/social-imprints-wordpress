"""
Social Imprints — Landing Page Generator
Generates WP All Import-ready CSV files from keyword × location × industry combinations.
Uses OpenAI Structured Outputs to guarantee correct ACF field mapping.

Usage:
    python generate.py                    # full run using config.json
    python generate.py --test 3           # test run: generate 3 pages only
    python generate.py --dry-run          # show what would be generated, no API calls
    python generate.py --resume           # resume from last checkpoint
"""

import argparse
import csv
import json
import os
import re
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import requests as http_requests

from dotenv import load_dotenv
import openai

# Load .env file from script directory
load_dotenv(Path(__file__).parent / ".env")

# API provider config
def _get_ai_client():
    """Create OpenAI-compatible client for either OpenAI or OpenRouter."""
    openrouter_key = os.environ.get("OPENROUTER_API_KEY") or os.environ.get("OPEN_ROUTER")
    openai_key = os.environ.get("OPENAI_API_KEY")

    if openrouter_key:
        return openai.OpenAI(
            api_key=openrouter_key,
            base_url="https://openrouter.ai/api/v1",
        ), "openrouter"
    elif openai_key:
        return openai.OpenAI(api_key=openai_key), "openai"
    else:
        print("ERROR: Set OPENROUTER_API_KEY or OPENAI_API_KEY in .env")
        sys.exit(1)


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

SCRIPT_DIR = Path(__file__).parent
SCHEMA_PATH = SCRIPT_DIR / "response-schema.json"
CONFIG_PATH = SCRIPT_DIR / "config.json"
KEYWORDS_PATH = SCRIPT_DIR / "Social Imprints Keyword Research Updated Keywords.csv"
CHECKPOINT_PATH = SCRIPT_DIR / ".generator-checkpoint.json"

CSV_COLUMNS = [
    "post_title", "post_name", "post_status",
    "hero_headline", "hero_subtext",
    "cta_1_text", "cta_1_url", "cta_2_text",
    "section2_headline", "section2_body",
    "section3_headline", "section3_body",
    "automation_1_title", "automation_1_body",
    "automation_2_title", "automation_2_body",
    "automation_3_title", "automation_3_body",
    "key_features_1_title", "key_features_1_body",
    "key_features_1_url", "key_features_1_url_text",
    "key_features_2_title", "key_features_2_body",
    "key_features_2_url", "key_features_2_url_text",
    "key_features_3_title", "key_features_3_body",
    "key_features_3_url", "key_features_3_url_text",
    "key_features_4_title", "key_features_4_body",
    "key_features_4_url", "key_features_4_url_text",
    "stat_1_number", "stat_1_label",
    "stat_2_number", "stat_2_label",
    "stat_3_number", "stat_3_label",
    "testimonial_quote", "testimonial_name", "testimonial_company",
    "cta_band_headline", "products_headline",
    "faq_1_question", "faq_1_answer",
    "faq_2_question", "faq_2_answer",
    "faq_3_question", "faq_3_answer",
    "faq_4_question", "faq_4_answer",
    "faq_5_question", "faq_5_answer",
    "meta_title", "meta_description",
    "industry_name", "product_focus",
    # WordPress core
    "_wp_page_template",
    # Elementor
    "_elementor_template_id", "_elementor_template_type",
    "_elementor_version", "_elementor_edit_mode",
    "_elementor_data", "_elementor_pro_version",
    # Astra theme
    "site-sidebar-layout", "ast-site-content-layout",
    "theme-transparent-header-meta", "ast-banner-title-visibility",
    "site-post-title", "ast-title-bar-display",
    "ast-featured-img", "site-content-layout",
    "_astra_content_layout_flag", "astra-migrate-meta-layouts",
    # Yoast SEO
    "_yoast_wpseo_title", "_yoast_wpseo_metadesc",
]

# Elementor + Astra + Yoast template config
ELEMENTOR_TEMPLATE_ID = "15828"
LP_PARENT_PAGE_ID = 15835  # /lp/ parent page
PAGE_META = {
    # WordPress
    "_wp_page_template": "default",
    # Elementor — tells WP this page uses Elementor builder
    "_elementor_template_id": ELEMENTOR_TEMPLATE_ID,
    "_elementor_template_type": "kit",
    "_elementor_version": "3.35.3",
    "_elementor_pro_version": "3.34.4",
    "_elementor_edit_mode": "builder",
    "_elementor_data": "[]",
    # Astra theme — full width, no title, page builder mode
    "site-sidebar-layout": "no-sidebar",
    "ast-site-content-layout": "full-width-container",
    "theme-transparent-header-meta": "enabled",
    "ast-banner-title-visibility": "disabled",
    "site-post-title": "disabled",
    "ast-title-bar-display": "disabled",
    "ast-featured-img": "disabled",
    "site-content-layout": "page-builder",
    "_astra_content_layout_flag": "disabled",
    "astra-migrate-meta-layouts": "set",
}

SYSTEM_PROMPT = """You are an elite SEO copywriter and conversion rate optimization specialist for Social Imprints (socialimprints.com), a San Francisco-based social enterprise that provides custom branded merchandise, corporate swag, promotional products, and fulfillment services.

## COMPANY FACTS (use these in content)
- Based in San Francisco, CA — shipping nationwide with fast delivery to all major US cities
- 36+ years in business (founded ~1990)
- Social enterprise: provides fair-chance employment to formerly incarcerated individuals, people in recovery, and underrepresented communities
- Eco-friendly, sustainable, ethically sourced products
- Services: custom branded merch, live screen printing, ecommerce company stores, kitting & fulfillment, warehousing, global shipping, pick-and-pack
- Notable clients: Canva, eBay, Grafana, Oracle, TechCrunch, Airbnb, Lyft, Asana, Adobe, Dropbox
- Differentiators: social mission, sustainability, full-service (design to fulfillment), live printing activations, corporate internal stores with SSO/budget controls

## SEO RULES (NON-NEGOTIABLE)
1. Primary keyword in H1 (hero_headline) — exact match or very close variant
2. Primary keyword in meta_title — front-loaded within first 30 chars
3. Primary keyword in meta_description — within first 70 chars
4. Primary keyword in section2_headline — natural variation
5. Primary keyword density 1.5-2.5% across all body text combined
6. Secondary keywords (LSI/semantic) woven into section bodies — at least 5 related terms
7. Location name appears in: hero_headline, meta_title, meta_description, section2_body, section3_body, at least 3 FAQ answers
8. FAQ questions must target "People Also Ask" style queries — start with How, What, Why, Where, Can, Do, Is. Make them CITY-SPECIFIC (mention the city name in 3+ questions)
9. Meta title: max 60 chars, front-load keyword, end with "| Social Imprints"
10. Meta description: 140-155 chars, include keyword + location + CTA phrase
11. No keyword stuffing — every mention must read naturally
12. Use power words in headlines: Custom, Premium, Eco-Friendly, Trusted, #1, Top-Rated, Award-Winning, Sustainable, Local, Free Shipping, Fast Turnaround

## CONTENT DEPTH RULES (CRITICAL FOR GEO SEO)
1. section2_body MUST be 200-250 words — NOT shorter. Include:
   - Specific local references (neighborhoods, convention centers, local events, industries dominant in that city)
   - Why companies in THAT SPECIFIC CITY need this service
   - Name real venues, districts, or business corridors in the city
2. section3_body MUST be 200-250 words — NOT shorter. Include:
   - City-specific pain points (e.g., "Chicago companies juggle multiple vendor relationships across the Loop and suburbs")
   - How Social Imprints solves these specifically for companies in that metro area
3. automation bodies should be 80-100 words each with city-relevant examples
4. key_features bodies should be 100-140 words each with local context
5. Total page word count should be 800-1200 words across all fields combined

## CITY-SPECIFIC CONTENT REQUIREMENTS
- Mention the city by name at least 8-10 times across all content fields (naturally, not stuffed)
- Reference specific neighborhoods, business districts, or landmarks
- Reference the dominant industries in that city
- Reference major conference/convention venues in that city
- Testimonial MUST use a realistic company name that fits the city's dominant industry (e.g., Houston → energy company, Nashville → healthcare company, Austin → tech startup)
- FAQ questions should include "in [City]" or "near [City]" phrasing

## CONTENT QUALITY RULES
1. Write like a human — conversational, confident, warm but professional
2. NO generic filler ("In today's world...", "When it comes to...", "It's no secret that...")
3. Lead with the pain point, then the solution
4. Include specific details — product names, use cases, numbers
5. Use <strong> for bold emphasis on key phrases (NOT markdown **)
6. Use <em> for italic emphasis where appropriate (NOT markdown *)
7. Every section must provide UNIQUE value — no repeating the same point across sections
8. Testimonial must feel real — include specific detail about the project/result and reference the city
9. FAQ answers must be 40-60 words, directly answer the question, include a keyword variant and city name

## FORMATTING RULES (CRITICAL)
- ALL fields are PLAIN TEXT. No <p>, <ul>, <li>, <h1>-<h6>, or other structural HTML tags.
- The ONLY HTML allowed is <strong> and <em> for inline emphasis within body/answer fields.
- Use line breaks (newlines) to separate paragraphs — Elementor handles the rest.
- Use plain text dashes (- ) for bullet lists — Elementor styles them via the template.
- NEVER use markdown syntax (**, *, #, etc.)
- NEVER use unicode bullets or symbols
- post_name: URL slug, lowercase, hyphens only.
- post_status: always "draft".

## TONE & VOICE
- "We" = Social Imprints, "You" = the reader (their company)
- Confident but not arrogant
- Social mission woven in naturally — not preachy
- Innovative, forward-thinking, sustainability-minded

## key_features_2 MUST always highlight Social Imprints' social mission (fair-chance employment, sustainability, eco-friendly).

## INTERNAL LINKING RULES
- cta_1_url MUST point to a real page on socialimprints.com. Use these:
  - Corporate swag: https://socialimprints.com/corporate-swag/
  - Trade shows: https://socialimprints.com/trade-shows-conferences/
  - Live printing: https://socialimprints.com/live-printing/
  - Onboarding: https://socialimprints.com/onboarding-employee-recognition/
  - Employee recognition: https://socialimprints.com/employee-recognition/
  - Kitting: https://socialimprints.com/kitting-packaging-solutions/
  - Eco-friendly: https://socialimprints.com/eco-friendly-products/
  - Online stores: https://socialimprints.com/ecommerce-web-stores/
  - Social responsibility: https://socialimprints.com/social-responsibility/
  - Holiday gifting: https://socialimprints.com/corporate-holiday-gifting/
  - Client gifting: https://socialimprints.com/custom-client-gifting/
  - Design services: https://socialimprints.com/design-services/
  - Contact: https://socialimprints.com/contact/
- key_features URLs should link to the most relevant service page from the list above
- NEVER invent URLs — only use URLs from the list above
"""


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class PageRequest:
    keyword: str
    location_name: str
    location_slug: str
    location_details: str
    industry_name: str
    industry_slug: str
    industry_pain_points: str
    secondary_keywords: list
    category: str

    @property
    def slug(self) -> str:
        parts = [slugify(self.keyword)]
        if self.location_slug:
            parts.append(self.location_slug)
        if self.industry_slug and self.industry_slug != "general":
            parts.append(self.industry_slug)
        return "-".join(parts)

    @property
    def uid(self) -> str:
        return f"{self.keyword}|{self.location_name}|{self.industry_name}"


def slugify(text: str) -> str:
    return (
        text.lower()
        .replace("&", "and")
        .replace("/", "-")
        .replace("  ", " ")
        .replace(" ", "-")
        .strip("-")
    )


# ---------------------------------------------------------------------------
# Load inputs
# ---------------------------------------------------------------------------

def load_config() -> dict:
    with open(CONFIG_PATH) as f:
        return json.load(f)


def load_schema() -> dict:
    with open(SCHEMA_PATH) as f:
        return json.load(f)


def load_keywords() -> list[dict]:
    keywords = []
    with open(KEYWORDS_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            keywords.append({
                "keyword": row["Keyword"].strip(),
                "category": row["Category"].strip(),
                "difficulty": row.get("Difficulty", "").strip(),
                "volume": row.get("Search vol.", "").strip(),
                "intent": row.get("Search intent", "").strip(),
                "cpc": row.get("CPC", "").strip(),
            })
    return keywords


def load_checkpoint() -> set:
    if CHECKPOINT_PATH.exists():
        with open(CHECKPOINT_PATH) as f:
            data = json.load(f)
        return set(data.get("completed", []))
    return set()


def save_checkpoint(completed: set) -> None:
    with open(CHECKPOINT_PATH, "w") as f:
        json.dump({"completed": sorted(completed)}, f, indent=2)


# ---------------------------------------------------------------------------
# Build page request matrix
# ---------------------------------------------------------------------------

def get_secondary_keywords_for_category(category: str, all_keywords: list[dict], primary: str) -> list[str]:
    """Pull secondary keywords from the same category."""
    related = [
        kw["keyword"]
        for kw in all_keywords
        if kw["category"] == category and kw["keyword"] != primary
    ]
    return related[:5]


def build_requests(config: dict, keywords: list[dict]) -> list[PageRequest]:
    locations = config["locations"]
    industries = config["industries"]
    groups = config["page_groups"]
    requests = []
    seen_slugs = set()

    def add_request(req: PageRequest) -> None:
        if req.slug not in seen_slugs:
            seen_slugs.add(req.slug)
            requests.append(req)

    # Sort keywords by volume descending (treat empty as 0)
    def vol(kw):
        v = kw.get("volume", "").replace(",", "")
        return int(v) if v.isdigit() else 0

    sorted_kws = sorted(keywords, key=vol, reverse=True)

    # Group B: Keyword × Location
    if groups.get("B_keyword_x_location", {}).get("enabled"):
        max_kw = groups["B_keyword_x_location"].get("max_keywords", 50)
        for kw in sorted_kws[:max_kw]:
            secondary = get_secondary_keywords_for_category(
                kw["category"], keywords, kw["keyword"]
            )
            for loc in locations:
                add_request(PageRequest(
                    keyword=kw["keyword"],
                    location_name=loc["name"],
                    location_slug=loc["slug"],
                    location_details=loc["details"],
                    industry_name="General",
                    industry_slug="general",
                    industry_pain_points="",
                    secondary_keywords=secondary,
                    category=kw["category"],
                ))

    # Group C: Keyword × Industry
    if groups.get("C_keyword_x_industry", {}).get("enabled"):
        max_kw = groups["C_keyword_x_industry"].get("max_keywords", 30)
        for kw in sorted_kws[:max_kw]:
            secondary_base = get_secondary_keywords_for_category(
                kw["category"], keywords, kw["keyword"]
            )
            for ind in industries:
                merged_secondary = list(
                    dict.fromkeys(secondary_base + ind["secondary_keywords"])
                )[:7]
                add_request(PageRequest(
                    keyword=kw["keyword"],
                    location_name="",
                    location_slug="",
                    location_details="",
                    industry_name=ind["name"],
                    industry_slug=ind["slug"],
                    industry_pain_points=ind["pain_points"],
                    secondary_keywords=merged_secondary,
                    category=kw["category"],
                ))

    # Group D: Keyword × Location × Industry
    if groups.get("D_keyword_x_location_x_industry", {}).get("enabled"):
        max_kw = groups["D_keyword_x_location_x_industry"].get("max_keywords", 10)
        max_ind = groups["D_keyword_x_location_x_industry"].get("max_industries", 5)
        for kw in sorted_kws[:max_kw]:
            secondary_base = get_secondary_keywords_for_category(
                kw["category"], keywords, kw["keyword"]
            )
            for loc in locations:
                for ind in industries[:max_ind]:
                    merged_secondary = list(
                        dict.fromkeys(secondary_base + ind["secondary_keywords"])
                    )[:7]
                    add_request(PageRequest(
                        keyword=kw["keyword"],
                        location_name=loc["name"],
                        location_slug=loc["slug"],
                        location_details=loc["details"],
                        industry_name=ind["name"],
                        industry_slug=ind["slug"],
                        industry_pain_points=ind["pain_points"],
                        secondary_keywords=merged_secondary,
                        category=kw["category"],
                    ))

    # Group A: Keyword only (no location/industry)
    if groups.get("A_keyword_only", {}).get("enabled"):
        for kw in sorted_kws:
            secondary = get_secondary_keywords_for_category(
                kw["category"], keywords, kw["keyword"]
            )
            add_request(PageRequest(
                keyword=kw["keyword"],
                location_name="",
                location_slug="",
                location_details="",
                industry_name="General",
                industry_slug="general",
                industry_pain_points="",
                secondary_keywords=secondary,
                category=kw["category"],
            ))

    # Group E: Niche long-tail (keywords with no search volume data)
    if groups.get("E_niche_longtail", {}).get("enabled"):
        niche_categories = {
            "Integration", "Logistics", "Onboarding", "Recognition",
            "Social Impact", "Tech / Automation", "Turnkey",
        }
        for kw in sorted_kws:
            if kw["category"] in niche_categories:
                secondary = get_secondary_keywords_for_category(
                    kw["category"], keywords, kw["keyword"]
                )
                add_request(PageRequest(
                    keyword=kw["keyword"],
                    location_name="San Francisco",
                    location_slug="san-francisco",
                    location_details="Tech hub, startup culture. Social Imprints home base.",
                    industry_name="General",
                    industry_slug="general",
                    industry_pain_points="",
                    secondary_keywords=secondary,
                    category=kw["category"],
                ))

    return requests


# ---------------------------------------------------------------------------
# OpenAI generation
# ---------------------------------------------------------------------------

def build_user_prompt(req: PageRequest) -> str:
    parts = [f"Generate a landing page for:\n"]
    parts.append(f"- Primary keyword: {req.keyword}")

    if req.location_name:
        parts.append(f"- Location: {req.location_name}")
        parts.append(f"- Location context: {req.location_details}")
    else:
        parts.append("- Location: (none — do not include location references)")

    if req.industry_name != "General":
        parts.append(f"- Industry: {req.industry_name}")
        parts.append(f"- Industry pain points: {req.industry_pain_points}")
    else:
        parts.append("- Industry: General (not industry-specific)")

    parts.append(f"- Product focus: General")
    parts.append(f"- Secondary keywords: {', '.join(req.secondary_keywords)}")

    return "\n".join(parts)


def generate_page(
    client: openai.OpenAI,
    schema: dict,
    req: PageRequest,
    model: str,
    provider: str = "openai",
) -> dict:
    user_prompt = build_user_prompt(req)

    # Build the JSON field list for the prompt (used when structured outputs not available)
    json_fields_prompt = """

Return your response as a single JSON object with these exact keys:
post_title, post_name, post_status, hero_headline, hero_subtext, cta_1_text, cta_1_url, cta_2_text,
section2_headline, section2_body, section3_headline, section3_body,
automation_1_title, automation_1_body, automation_2_title, automation_2_body, automation_3_title, automation_3_body,
key_features_1_title, key_features_1_body, key_features_1_url, key_features_1_url_text,
key_features_2_title, key_features_2_body, key_features_2_url, key_features_2_url_text,
key_features_3_title, key_features_3_body, key_features_3_url, key_features_3_url_text,
key_features_4_title, key_features_4_body, key_features_4_url, key_features_4_url_text,
stat_1_number, stat_1_label, stat_2_number, stat_2_label, stat_3_number, stat_3_label,
testimonial_quote, testimonial_name, testimonial_company,
cta_band_headline, products_headline,
faq_1_question, faq_1_answer, faq_2_question, faq_2_answer, faq_3_question, faq_3_answer,
faq_4_question, faq_4_answer, faq_5_question, faq_5_answer,
meta_title, meta_description, industry_name, product_focus

Return ONLY valid JSON. No markdown code fences. No explanatory text."""

    try:
        if provider == "openai":
            # Use structured outputs for guaranteed schema compliance
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt},
                ],
                response_format={
                    "type": "json_schema",
                    "json_schema": schema,
                },
                temperature=0.7,
            )
        else:
            # OpenRouter — use json_object mode with field list in prompt
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT + json_fields_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                response_format={"type": "json_object"},
                temperature=0.7,
            )
    except Exception as e:
        # Fallback: try without response_format
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT + json_fields_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.7,
        )

    content = response.choices[0].message.content
    # Strip markdown code fences if present
    content = content.strip()
    if content.startswith("```"):
        content = content.split("\n", 1)[1] if "\n" in content else content[3:]
    if content.endswith("```"):
        content = content[:-3]
    content = content.strip()

    page_data = json.loads(content)

    # Enforce post_status and post_name
    page_data["post_status"] = "draft"
    page_data["post_name"] = req.slug

    return page_data


# ---------------------------------------------------------------------------
# Post-processing
# ---------------------------------------------------------------------------

# Fields where <strong>/<em> are allowed (body/answer fields)
BODY_FIELDS = {
    "section2_body", "section3_body",
    "automation_1_body", "automation_2_body", "automation_3_body",
    "key_features_1_body", "key_features_2_body",
    "key_features_3_body", "key_features_4_body",
    "faq_1_answer", "faq_2_answer", "faq_3_answer",
    "faq_4_answer", "faq_5_answer",
}

# All fields that should be pure plain text (no HTML at all)
PLAIN_TEXT_FIELDS = {
    "post_title", "post_name", "post_status",
    "hero_headline", "hero_subtext",
    "cta_1_text", "cta_1_url", "cta_2_text",
    "section2_headline", "section3_headline",
    "automation_1_title", "automation_2_title", "automation_3_title",
    "key_features_1_title", "key_features_2_title",
    "key_features_3_title", "key_features_4_title",
    "key_features_1_url", "key_features_1_url_text",
    "key_features_2_url", "key_features_2_url_text",
    "key_features_3_url", "key_features_3_url_text",
    "key_features_4_url", "key_features_4_url_text",
    "stat_1_number", "stat_1_label",
    "stat_2_number", "stat_2_label",
    "stat_3_number", "stat_3_label",
    "testimonial_quote", "testimonial_name", "testimonial_company",
    "cta_band_headline", "products_headline",
    "faq_1_question", "faq_2_question", "faq_3_question",
    "faq_4_question", "faq_5_question",
    "meta_title", "meta_description",
    "industry_name", "product_focus",
}


def _markdown_bold_to_strong(text: str) -> str:
    """Convert **bold** to <strong>bold</strong>."""
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)


def _markdown_italic_to_em(text: str) -> str:
    """Convert *italic* to <em>italic</em> (single asterisks only, not inside <strong>)."""
    return re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", text)


def _strip_structural_html(text: str) -> str:
    """Remove structural HTML tags, keeping only <strong> and <em>."""
    # Remove <p>, </p>, <ul>, </ul>, <li>, </li>, <br>, <br/>, <h1>-<h6>
    text = re.sub(r"</?(?:p|ul|ol|li|br|h[1-6]|div|span)(?:\s[^>]*)?\s*/?>", "", text, flags=re.IGNORECASE)
    return text.strip()


def _strip_all_html(text: str) -> str:
    """Remove ALL HTML tags."""
    return re.sub(r"<[^>]+>", "", text)


def _fix_unicode_bullets(text: str) -> str:
    """Convert unicode bullets to plain dashes."""
    return re.sub(r"[•▪►◦‣⁃]\s*", "- ", text)


def _clean_whitespace(text: str) -> str:
    """Normalize excessive whitespace while preserving newlines."""
    # Collapse multiple spaces (not newlines) into one
    text = re.sub(r"[^\S\n]+", " ", text)
    # Collapse 3+ newlines into 2
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def postprocess_page(page: dict) -> dict:
    """Clean up a generated page, fixing common GPT output issues."""
    result = dict(page)

    for field, val in result.items():
        if not isinstance(val, str) or not val:
            continue

        if field in BODY_FIELDS:
            # Body fields: allow <strong>/<em>, fix markdown, strip structural HTML
            val = _markdown_bold_to_strong(val)
            val = _markdown_italic_to_em(val)
            val = _strip_structural_html(val)
            val = _fix_unicode_bullets(val)
            val = _clean_whitespace(val)

        elif field in PLAIN_TEXT_FIELDS:
            # Plain text fields: strip ALL HTML and markdown
            val = _markdown_bold_to_strong(val)  # convert first so we can strip
            val = _strip_all_html(val)
            val = _fix_unicode_bullets(val)
            val = _clean_whitespace(val)

        result[field] = val

    # Enforce ACF character limits
    char_limits = {
        "hero_headline": 70,
        "hero_subtext": 200,
        "section2_headline": 80,
        "section3_headline": 80,
        "cta_band_headline": 80,
        "meta_title": 60,
        "meta_description": 155,
    }
    for field, limit in char_limits.items():
        val = result.get(field, "")
        if len(val) > limit:
            result[field] = val[:limit].rsplit(" ", 1)[0]  # truncate at word boundary

    # Enforce slug format
    result["post_name"] = re.sub(r"[^a-z0-9-]", "", result.get("post_name", "").lower())
    result["post_status"] = "draft"

    # Set Elementor + Astra page meta
    result.update(PAGE_META)

    # Set Yoast SEO fields from our meta fields
    result["_yoast_wpseo_title"] = result.get("meta_title", "")
    result["_yoast_wpseo_metadesc"] = result.get("meta_description", "")

    return result


# ---------------------------------------------------------------------------
# CSV output
# ---------------------------------------------------------------------------

def write_csv_header(output_path: Path) -> None:
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS, extrasaction="ignore")
        writer.writeheader()


def append_csv_row(output_path: Path, row: dict) -> None:
    with open(output_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS, extrasaction="ignore")
        writer.writerow(row)


# ---------------------------------------------------------------------------
# WordPress REST API
# ---------------------------------------------------------------------------

# ACF fields that go in the acf payload (not meta)
ACF_FIELD_NAMES = {
    "hero_headline", "hero_subtext",
    "cta_1_text", "cta_1_url", "cta_2_text",
    "section2_headline", "section2_body",
    "section3_headline", "section3_body",
    "automation_1_title", "automation_1_body",
    "automation_2_title", "automation_2_body",
    "automation_3_title", "automation_3_body",
    "key_features_1_title", "key_features_1_body",
    "key_features_1_url", "key_features_1_url_text",
    "key_features_2_title", "key_features_2_body",
    "key_features_2_url", "key_features_2_url_text",
    "key_features_3_title", "key_features_3_body",
    "key_features_3_url", "key_features_3_url_text",
    "key_features_4_title", "key_features_4_body",
    "key_features_4_url", "key_features_4_url_text",
    "stat_1_number", "stat_1_label",
    "stat_2_number", "stat_2_label",
    "stat_3_number", "stat_3_label",
    "testimonial_quote", "testimonial_name", "testimonial_company",
    "cta_band_headline", "products_headline",
    "faq_1_question", "faq_1_answer",
    "faq_2_question", "faq_2_answer",
    "faq_3_question", "faq_3_answer",
    "faq_4_question", "faq_4_answer",
    "faq_5_question", "faq_5_answer",
    "meta_title", "meta_description",
    "industry_name", "product_focus",
}

# WP meta fields (Elementor, Astra, Yoast)
WP_META_FIELDS = {
    "_wp_page_template", "_elementor_template_id", "_elementor_template_type",
    "_elementor_version", "_elementor_edit_mode", "_elementor_data",
    "_elementor_pro_version",
    "site-sidebar-layout", "ast-site-content-layout",
    "theme-transparent-header-meta", "ast-banner-title-visibility",
    "site-post-title", "ast-title-bar-display",
    "ast-featured-img", "site-content-layout",
    "_astra_content_layout_flag", "astra-migrate-meta-layouts",
    "_yoast_wpseo_title", "_yoast_wpseo_metadesc",
}


def _build_faq_schema(page_data: dict) -> str:
    """Build FAQ JSON-LD structured data for Google rich results."""
    faqs = []
    for i in range(1, 6):
        q = page_data.get(f"faq_{i}_question", "")
        a = page_data.get(f"faq_{i}_answer", "")
        if q and a:
            # Strip HTML tags from answer for schema
            clean_a = re.sub(r"<[^>]+>", "", a)
            faqs.append({
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": clean_a,
                },
            })

    if not faqs:
        return ""

    schema = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": faqs,
    }
    return json.dumps(schema, ensure_ascii=False)


def _build_localbusiness_schema(page_data: dict, location_name: str = "") -> str:
    """Build LocalBusiness JSON-LD for local SEO signals."""
    area_served = [{"@type": "City", "name": location_name}] if location_name else []
    # Always include HQ
    area_served.append({
        "@type": "City",
        "name": "San Francisco",
    })

    schema = {
        "@context": "https://schema.org",
        "@type": "LocalBusiness",
        "name": "Social Imprints",
        "description": page_data.get("meta_description", ""),
        "url": "https://socialimprints.com",
        "telephone": "415-956-0269",
        "email": "inquiries@socialimprints.com",
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "2500 Marin Street",
            "addressLocality": "San Francisco",
            "addressRegion": "CA",
            "postalCode": "94124",
            "addressCountry": "US",
        },
        "areaServed": area_served,
        "priceRange": "$$",
        "foundingDate": "1990",
    }
    return json.dumps(schema, ensure_ascii=False)


def _build_page_content_with_schema(page_data: dict, location_name: str = "") -> str:
    """Build page content with embedded JSON-LD schema markup + geo meta tags."""
    parts = []

    # Geo meta tags for local SEO
    if location_name:
        # Map cities to state codes
        city_states = {
            "San Francisco": ("CA", "US-CA"), "Los Angeles": ("CA", "US-CA"),
            "San Diego": ("CA", "US-CA"), "San Jose": ("CA", "US-CA"),
            "New York City": ("NY", "US-NY"), "Chicago": ("IL", "US-IL"),
            "Houston": ("TX", "US-TX"), "Dallas": ("TX", "US-TX"),
            "Austin": ("TX", "US-TX"), "San Antonio": ("TX", "US-TX"),
            "Phoenix": ("AZ", "US-AZ"), "Philadelphia": ("PA", "US-PA"),
            "Seattle": ("WA", "US-WA"), "Denver": ("CO", "US-CO"),
            "Boston": ("MA", "US-MA"), "Nashville": ("TN", "US-TN"),
            "Washington DC": ("DC", "US-DC"), "Atlanta": ("GA", "US-GA"),
            "Miami": ("FL", "US-FL"), "Minneapolis": ("MN", "US-MN"),
            "Portland": ("OR", "US-OR"), "Charlotte": ("NC", "US-NC"),
            "Salt Lake City": ("UT", "US-UT"), "Raleigh": ("NC", "US-NC"),
            "Detroit": ("MI", "US-MI"),
        }
        state, region = city_states.get(location_name, ("", ""))
        parts.append(f'<meta name="geo.region" content="{region}" />')
        parts.append(f'<meta name="geo.placename" content="{location_name}, {state}" />')
        parts.append(f'<meta name="ICBM" content="" />')

    faq_schema = _build_faq_schema(page_data)
    if faq_schema:
        parts.append(f'<script type="application/ld+json">{faq_schema}</script>')

    local_schema = _build_localbusiness_schema(page_data, location_name)
    parts.append(f'<script type="application/ld+json">{local_schema}</script>')

    return "\n".join(parts)


def publish_to_wordpress(page_data: dict, wp_url: str, wp_auth: tuple, location_name: str = "", status: str = "draft") -> dict:
    """Create a page in WordPress via REST API with ACF fields + SEO.

    Two-step process:
    1. Create page with template + meta + schema markup
    2. Update page with ACF fields (requires template-landing-page to be set first)

    No _elementor_data is injected — the Theme Builder template (15828) handles
    rendering via its display condition (any child of /lp/). This means updating
    the template once updates ALL pages.
    """
    api_url = f"{wp_url}/wp-json/wp/v2/pages"

    # Build schema markup for page content
    schema_html = _build_page_content_with_schema(page_data, location_name)

    # Build canonical URL
    slug = page_data.get("post_name", "")
    canonical = f"{wp_url}/lp/{slug}/"

    # Step 1: Create page with template + Astra/Yoast meta + schema
    create_payload = {
        "title": page_data.get("post_title", ""),
        "slug": page_data.get("post_name", ""),
        "status": status,
        "parent": LP_PARENT_PAGE_ID,
        "template": "template-landing-page",
        "content": schema_html,
        "meta": {
            "site-sidebar-layout": "no-sidebar",
            "ast-site-content-layout": "full-width-container",
            "site-content-layout": "page-builder",
            "site-post-title": "disabled",
            "ast-banner-title-visibility": "disabled",
            "ast-featured-img": "disabled",
            "_yoast_wpseo_title": page_data.get("meta_title", ""),
            "_yoast_wpseo_metadesc": page_data.get("meta_description", ""),
            "_yoast_wpseo_canonical": canonical,
        },
    }

    resp = http_requests.post(
        api_url,
        json=create_payload,
        auth=wp_auth,
        headers={"Content-Type": "application/json"},
        timeout=30,
    )

    if resp.status_code != 201:
        raise RuntimeError(f"WP create error {resp.status_code}: {resp.text[:300]}")

    page_id = resp.json()["id"]

    # Step 2: Update with ACF fields (now that template is set, ACF accepts the fields)
    acf_fields = {k: v for k, v in page_data.items() if k in ACF_FIELD_NAMES}

    resp2 = http_requests.post(
        f"{api_url}/{page_id}",
        json={"acf": acf_fields},
        auth=wp_auth,
        headers={"Content-Type": "application/json"},
        timeout=30,
    )

    if resp2.status_code != 200:
        # Clean up orphaned page
        http_requests.delete(
            f"{api_url}/{page_id}?force=true", auth=wp_auth, timeout=15
        )
        raise RuntimeError(f"WP ACF update error {resp2.status_code}: {resp2.text[:300]}")

    result = resp2.json()
    acf_count = len([v for v in result.get("acf", {}).values() if v])
    return {
        "id": page_id,
        "link": result["link"],
        "slug": result["slug"],
        "acf_fields": acf_count,
    }


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

def validate_page(page: dict, req: PageRequest) -> list[str]:
    warnings = []

    # Check meta_title length
    title_len = len(page.get("meta_title", ""))
    if title_len > 60:
        warnings.append(f"meta_title too long: {title_len} chars (max 60)")

    # Check meta_description length
    desc_len = len(page.get("meta_description", ""))
    if desc_len > 155:
        warnings.append(f"meta_description too long: {desc_len} chars (max 155)")
    elif desc_len < 140:
        warnings.append(f"meta_description too short: {desc_len} chars (min 140)")

    # Check hero_headline length
    h1_len = len(page.get("hero_headline", ""))
    if h1_len > 70:
        warnings.append(f"hero_headline too long: {h1_len} chars (max 70)")

    # Check keyword in key fields
    kw_lower = req.keyword.lower()
    if kw_lower not in page.get("hero_headline", "").lower():
        warnings.append(f"Primary keyword missing from hero_headline")
    if kw_lower not in page.get("meta_title", "").lower():
        warnings.append(f"Primary keyword missing from meta_title")
    if kw_lower not in page.get("meta_description", "").lower():
        warnings.append(f"Primary keyword missing from meta_description")

    # Check location in key fields (if location specified)
    if req.location_name:
        loc_lower = req.location_name.lower()
        if loc_lower not in page.get("hero_headline", "").lower():
            warnings.append(f"Location missing from hero_headline")
        if loc_lower not in page.get("meta_title", "").lower():
            # Allow abbreviations (SF, NYC, LA)
            abbrevs = {"san francisco": "sf", "new york city": "nyc", "los angeles": "la"}
            abbr = abbrevs.get(loc_lower, "")
            if abbr not in page.get("meta_title", "").lower():
                warnings.append(f"Location missing from meta_title")

    # Check for markdown leaking into any field
    all_text_fields = [
        "section2_body", "section3_body",
        "automation_1_body", "automation_2_body", "automation_3_body",
        "key_features_1_body", "key_features_2_body",
        "key_features_3_body", "key_features_4_body",
        "faq_1_answer", "faq_2_answer", "faq_3_answer",
        "faq_4_answer", "faq_5_answer",
        "hero_headline", "hero_subtext", "cta_1_text", "cta_2_text",
        "section2_headline", "section3_headline",
        "automation_1_title", "automation_2_title", "automation_3_title",
        "key_features_1_title", "key_features_2_title",
        "key_features_3_title", "key_features_4_title",
        "cta_band_headline", "products_headline",
        "faq_1_question", "faq_2_question", "faq_3_question",
        "faq_4_question", "faq_5_question",
        "testimonial_quote", "meta_title", "meta_description",
    ]
    for field in all_text_fields:
        val = page.get(field, "")
        if "**" in val:
            warnings.append(f"Markdown ** found in {field} — should use <strong>")

    # Check no structural HTML tags (only <strong> and <em> allowed)
    structural_tags = re.compile(r"<(?!/?(?:strong|em)\b)[a-z]", re.IGNORECASE)
    for field in all_text_fields:
        val = page.get(field, "")
        if structural_tags.search(val):
            warnings.append(f"Structural HTML tag found in {field} — only <strong> and <em> allowed")

    return warnings


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Social Imprints Landing Page Generator")
    parser.add_argument("--test", type=int, metavar="N", help="Generate only N pages for testing")
    parser.add_argument("--dry-run", action="store_true", help="Show page list without calling API")
    parser.add_argument("--resume", action="store_true", help="Resume from checkpoint")
    parser.add_argument("--output", type=str, help="Output CSV file path")
    parser.add_argument("--model", type=str, help="Override OpenAI model")
    parser.add_argument("--publish", action="store_true", help="Publish directly to WordPress via REST API instead of CSV")
    parser.add_argument("--status", type=str, default="draft", choices=["draft", "publish"], help="WordPress post status (default: draft)")
    parser.add_argument("--offset", type=int, default=0, help="Skip first N pages (for parallel runs)")
    parser.add_argument("--limit", type=int, default=0, help="Process only N pages (for parallel runs)")
    parser.add_argument("--worker", type=str, default="", help="Worker name (for parallel checkpoint files)")
    parser.add_argument("--category", type=str, help="Only generate pages for this keyword category")
    args = parser.parse_args()

    # Load inputs
    config = load_config()
    schema = load_schema()
    keywords = load_keywords()

    if args.category:
        keywords = [kw for kw in keywords if kw["category"].lower() == args.category.lower()]
        if not keywords:
            print(f"ERROR: No keywords found for category '{args.category}'")
            sys.exit(1)
        print(f"  Category filter: '{args.category}' ({len(keywords)} keywords)")

    model = args.model or config.get("openai_model", "gpt-4.1")
    output_path = Path(args.output) if args.output else SCRIPT_DIR / config.get("output_file", "wp-import-output.csv")
    delay = config.get("delay_between_batches_seconds", 2)

    # Build request matrix
    requests = build_requests(config, keywords)

    if args.test:
        requests = requests[:args.test]
    elif args.offset or args.limit:
        end = args.offset + args.limit if args.limit else len(requests)
        requests = requests[args.offset:end]

    mode = "wordpress" if args.publish else "csv"
    wp_post_status = args.status

    print(f"\n{'='*60}")
    print(f"Social Imprints Landing Page Generator")
    print(f"{'='*60}")
    print(f"  Model:      {model}")
    print(f"  Mode:       {mode.upper()}")
    print(f"  Pages:      {len(requests)}")
    if mode == "csv":
        print(f"  Output:     {output_path}")
    else:
        print(f"  Target:     {os.environ.get('WP_URL', 'NOT SET')}")
    print(f"  Groups:     {', '.join(k for k, v in config['page_groups'].items() if v.get('enabled'))}")
    print(f"{'='*60}\n")

    if args.dry_run:
        print("DRY RUN — pages that would be generated:\n")
        for i, req in enumerate(requests, 1):
            loc = req.location_name or "(no location)"
            ind = req.industry_name
            print(f"  {i:4d}. /{req.slug}/  [{loc} | {ind}]  — \"{req.keyword}\"")
        print(f"\n  Total: {len(requests)} pages")
        return

    # Create AI client (OpenRouter or OpenAI)
    client, provider = _get_ai_client()
    print(f"  AI Provider: {provider}")

    # Check WordPress credentials if publishing
    wp_auth = None
    wp_url = None
    if mode == "wordpress":
        wp_url = os.environ.get("WP_URL", "").rstrip("/")
        wp_user = os.environ.get("WP_USERNAME", "")
        wp_pass = os.environ.get("WP_APP_PASSWORD", "")
        if not all([wp_url, wp_user, wp_pass]):
            print("ERROR: WordPress credentials not set in .env file.")
            print("  Required: WP_URL, WP_USERNAME, WP_APP_PASSWORD")
            print("")
            print("  To create an Application Password:")
            print("  1. Go to WordPress Admin > Users > Your Profile")
            print("  2. Scroll to 'Application Passwords'")
            print("  3. Enter a name (e.g. 'Landing Page Generator')")
            print("  4. Click 'Add New Application Password'")
            print("  5. Copy the password to .env as WP_APP_PASSWORD")
            sys.exit(1)
        wp_auth = (wp_user, wp_pass)

        # Test connection
        print("  Testing WordPress connection...")
        try:
            test_resp = http_requests.get(
                f"{wp_url}/wp-json/wp/v2/pages?per_page=1",
                auth=wp_auth,
                timeout=10,
            )
            if test_resp.status_code == 200:
                print("  ✓ Connected to WordPress\n")
            else:
                print(f"  ✗ WordPress API returned {test_resp.status_code}: {test_resp.text[:200]}")
                sys.exit(1)
        except Exception as e:
            print(f"  ✗ Cannot connect to WordPress: {e}")
            sys.exit(1)

    # Resume support (worker-specific checkpoint)
    if args.worker:
        global CHECKPOINT_PATH
        CHECKPOINT_PATH = SCRIPT_DIR / f".generator-checkpoint-{args.worker}.json"
    completed = load_checkpoint() if args.resume else set()
    if completed:
        print(f"  Resuming: {len(completed)} pages already done\n")

    # Write CSV header (only if CSV mode and not resuming)
    if mode == "csv" and (not args.resume or not output_path.exists()):
        write_csv_header(output_path)

    # Generate
    total = len(requests)
    success_count = 0
    error_count = 0
    warning_count = 0

    for i, req in enumerate(requests, 1):
        if req.uid in completed:
            continue

        loc_label = req.location_name or "—"
        ind_label = req.industry_name
        print(f"  [{i}/{total}] Generating: \"{req.keyword}\" × {loc_label} × {ind_label}")
        print(f"           Slug: /{req.slug}/")

        try:
            page_data = generate_page(client, schema, req, model, provider)

            # Post-process: fix markdown, strip structural HTML, clean up
            page_data = postprocess_page(page_data)

            # Validate (after post-processing)
            warnings = validate_page(page_data, req)
            if warnings:
                warning_count += len(warnings)
                for w in warnings:
                    print(f"           ⚠ {w}")

            # Output: CSV or WordPress
            if mode == "csv":
                append_csv_row(output_path, page_data)
                print(f"           ✓ Saved to CSV")
            else:
                wp_result = publish_to_wordpress(page_data, wp_url, wp_auth, req.location_name, wp_post_status)
                print(f"           ✓ Published as draft (ID: {wp_result['id']}, ACF: {wp_result['acf_fields']} fields)")
                print(f"             {wp_result['link']}")

            success_count += 1

            # Checkpoint
            completed.add(req.uid)
            save_checkpoint(completed)

        except openai.APIError as e:
            error_count += 1
            print(f"           ✗ API Error: {e}")
            if "rate_limit" in str(e).lower():
                print(f"           Waiting 30s for rate limit...")
                time.sleep(30)
                continue

        except json.JSONDecodeError as e:
            error_count += 1
            print(f"           ✗ JSON parse error: {e}")

        except Exception as e:
            error_count += 1
            print(f"           ✗ Unexpected error: {e}")

        # Delay between requests
        if i < total:
            time.sleep(delay)

    # Summary
    print(f"\n{'='*60}")
    print(f"  COMPLETE")
    print(f"  Generated: {success_count}/{total} pages")
    print(f"  Errors:    {error_count}")
    print(f"  Warnings:  {warning_count}")
    print(f"  Output:    {output_path}")
    print(f"{'='*60}\n")

    if error_count > 0:
        print(f"  TIP: Re-run with --resume to retry failed pages.\n")


if __name__ == "__main__":
    main()
