# Social Imprints — Landing Page Template Specification

## Overview

Programmatic SEO landing pages for socialimprints.com. Each page is built from an **Elementor template** bound to **ACF (Advanced Custom Fields)** fields. Content is generated at scale by crossing keywords with dimensions (industry, location, product type, use case) and imported via CSV.

---

## Template Sections & ACF Field Mapping

### 1. Hero Section

Light blue/gray background band. Headline left, image right.

| Field | ACF Name | Type | Constraints | Example |
|---|---|---|---|---|
| Headline (H1) | `hero_headline` | text | **Required**, max 70 chars | "Recruitment Swag & Branded Gifting for Hiring Events" |
| Subtext | `hero_subtext` | textarea | **Required**, max 200 chars | "Stand out at job fairs, campus recruiting, and hiring events with custom-branded eco-friendly swag, memorable giveaways, and seamless fulfillment" |
| Hero Image | `hero_image` | image | 800×600px recommended | Industry/use-case specific photo |
| Primary CTA Text | `cta_1_text` | text | **Required** | "View the catalog" |
| Primary CTA URL | `cta_1_url` | url | — | `https://socialimprints.com/shop/...` |
| Secondary CTA Text | `cta_2_text` | text | — | "Plan my recruiting" |

**Design notes:**
- Headline: large, dark maroon serif font
- Subtext: gray body copy, 2-3 sentences
- CTAs: yellow buttons side by side
- Image: right-aligned with rounded corners

---

### 2. Key Features Section (4 cards)

White background. Section headline + body paragraph, then 4 feature cards in a 2×2 grid.

| Field | ACF Name | Type | Constraints | Example |
|---|---|---|---|---|
| Section Headline (H2) | `section2_headline` | text | **Required**, max 80 chars | "Make Every Candidate Touchpoint Unforgettable" |
| Section Body | `section2_body` | textarea | **Required**, 150-200 words | Industry-specific pain points and how Social Imprints solves them |

**Feature Cards (×4):**

| Field | ACF Name | Type | Example |
|---|---|---|---|
| Card N Title | `key_features_[1-4]_title` | text | "Recruitment Events & Campus Fairs" |
| Card N Body | `key_features_[1-4]_body` | textarea | Body with bullet points (• format) |
| Card N Link URL | `key_features_[1-4]_url` | url | `https://socialimprints.com/corporate-internal-stores/` |
| Card N Link Text | `key_features_[1-4]_url_text` | text | "Explore Internal Stores" |

**Design notes:**
- Each card has: image (top) → bold title → body paragraph → bullet points → underlined link
- Card 2 typically highlights the **social mission** (fair-chance employment, sustainability)
- Card 3 typically highlights **live printing / on-site activations**
- Card 4 can be empty (placeholder with "+" icon) or populated

**Content patterns observed:**
- Card bodies use bullet points (• prefix) for scannability
- Bold text used for emphasis on key differentiators
- Warm, professional tone

---

### 3. Automation Section (3 cards)

White background. Section headline + pain-point paragraph, then 3 workflow cards in a row.

| Field | ACF Name | Type | Constraints | Example |
|---|---|---|---|---|
| Section Headline (H2) | `section3_headline` | text | **Required**, max 80 chars | "More Than Swag. A Smarter Way to Run Events." |
| Section Body | `section3_body` | textarea | **Required**, 150-200 words | Pain points with bold text, then pivot to solution |

**Automation Cards (×3):**

| Field | ACF Name | Type | Example |
|---|---|---|---|
| Card N Title | `automation_[1-3]_title` | text | "Automate Planning & Approval" |
| Card N Body | `automation_[1-3]_body` | textarea | Body with bullet points |

**Design notes:**
- Each card has: illustrated infographic (top) → bold title → body paragraph → bullet list
- Cards represent a **workflow sequence**: Plan → Ship → Return/Restock
- Section body uses **bold text** to call out pain points ("tracking swag in spreadsheets, coordinating multiple vendors...")

**Typical workflow pattern:**
1. **Card 1 — Planning**: custom internal store, pre-approved assortments, budget controls, inventory tracking
2. **Card 2 — Fulfillment**: automatic shipping, no vendor coordination, seamless returns
3. **Card 3 — Post-event**: return labels, restocking, secure storage, inventory reuse

---

### 4. Stats Bar (3 stats)

Horizontal band with 3 key metrics.

| Field | ACF Name | Type | Example |
|---|---|---|---|
| Stat 1 Number | `stat_1_number` | text | "10,000+" |
| Stat 1 Label | `stat_1_label` | text | "Items Delivered" |
| Stat 2 Number | `stat_2_number` | text | "500+" |
| Stat 2 Label | `stat_2_label` | text | "Happy Clients" |
| Stat 3 Number | `stat_3_number` | text | "36" |
| Stat 3 Label | `stat_3_label` | text | "Years in Business" |

**Content notes:**
- Stats should be impressive but truthful company-wide metrics
- Can be reused across pages or customized per industry
- Stat 3 placeholder says "36" for years in business (founded ~1990)

---

### 5. Testimonial

Blockquote section for social proof. Used in schema markup.

| Field | ACF Name | Type | Example |
|---|---|---|---|
| Quote | `testimonial_quote` | textarea | Customer testimonial text |
| Customer Name | `testimonial_name` | text | "Jane Smith" |
| Company | `testimonial_company` | text | "UCSF Medical Center" |

**Content notes:**
- Industry-matched testimonials preferred
- Used for schema markup (rich results)

---

### 6. CTA Band

Mid-page call-to-action strip.

| Field | ACF Name | Type | Constraints | Example |
|---|---|---|---|---|
| Headline | `cta_band_headline` | text | Max 80 chars | "Get the perfect items for your next healthcare event" |

---

### 7. Products Section

Featured products headline.

| Field | ACF Name | Type | Example |
|---|---|---|---|
| Headline | `products_headline` | text | "Most Popular Products for Healthcare Teams" |

---

### 8. FAQ Section (5 questions)

Dark background (navy/charcoal). Accordion-style expandable Q&A. Left side: "FAQ / ASK US ANYTHING" in large white bold text.

| Field | ACF Name | Type | Example |
|---|---|---|---|
| FAQ N Question | `faq_[1-5]_question` | text | "Do You Still Sell Swag And Giveaways?" |
| FAQ N Answer | `faq_[1-5]_answer` | textarea (40-60 words) | "Yes — premium, eco-friendly trade show swag is core to what we do. The difference is that it's managed through a smarter system." |

**Content notes:**
- Questions should target common search queries for SEO
- Answers are 40-60 words (used in FAQ schema markup for Google rich results)
- Questions use Title Case
- FAQ 5 question field is `textarea` type (likely a mistake in ACF, but noted)

**Example questions from recruiting page:**
1. "Do You Still Sell Swag And Giveaways?"
2. "Are Sustainable Products Required?"
3. "Can We Mix Eco-Friendly And Premium Retail Brands?"
4. "What Happens To Leftover Swag?"
5. "Is This Good For Companies With Many Events?"

---

### 9. SEO Meta Fields

| Field | ACF Name | Type | Constraints | Example |
|---|---|---|---|---|
| Meta Title | `meta_title` | text | **Required**, 50-60 chars | "Custom Healthcare Promotional Products \| Social Imprints" |
| Meta Description | `meta_description` | textarea | **Required**, 140-155 chars | Primary keyword + clear value prop |

---

### 10. Taxonomy / Internal Tracking

| Field | ACF Name | Type | Example |
|---|---|---|---|
| Industry Name | `industry_name` | text | "Healthcare", "Education", "Tech" |
| Product Focus | `product_focus` | text | "Drinkware", "Apparel", "Tech Accessories" |

---

## Complete ACF Field List (42 fields)

```
hero_headline          (text, required, max 70)
hero_subtext           (textarea, required, max 200)
hero_image             (image)
cta_1_text             (text, required)
cta_1_url              (url)
cta_2_text             (text)
section2_headline      (text, required, max 80)
section2_body          (textarea, required)
section3_headline      (text, required, max 80)
section3_body          (textarea, required)
stat_1_number          (text)
stat_1_label           (text)
stat_2_number          (text)
stat_2_label           (text)
stat_3_number          (text)
stat_3_label           (text)
testimonial_quote      (textarea)
testimonial_name       (text)
testimonial_company    (text)
cta_band_headline      (text, max 80)
products_headline      (text)
automation_1_title     (text)
automation_1_body      (textarea)
automation_2_title     (text)
automation_2_body      (textarea)
automation_3_title     (text)
automation_3_body      (textarea)
key_features_1_title   (text)
key_features_1_body    (textarea)
key_features_1_url     (url)
key_features_1_url_text (text)
key_features_2_title   (text)
key_features_2_body    (textarea)
key_features_2_url     (url)
key_features_2_url_text (text)
key_features_3_title   (text)
key_features_3_body    (textarea)
key_features_3_url     (url)
key_features_3_url_text (text)
key_features_4_title   (text)
key_features_4_body    (textarea)
key_features_4_url     (url)
key_features_4_url_text (text)
faq_1_question         (text)
faq_1_answer           (textarea)
faq_2_question         (text)
faq_2_answer           (textarea)
faq_3_question         (text)
faq_3_answer           (textarea)
faq_4_question         (text)
faq_4_answer           (textarea)
faq_5_question         (textarea)
faq_5_answer           (textarea)
meta_title             (text, required, max 60)
meta_description       (textarea, required, max 155)
industry_name          (text)
product_focus          (text)
```

---

## Keyword Research Summary

**Source:** `Social Imprints Keyword Research Updated Keywords.csv`
**Total keywords:** 221 across 18 categories

### Keyword Categories (by page type)

| Category | Count | Top Search Vol. | Notes |
|---|---|---|---|
| **Promotional Items** | 19 | 3,600 ("custom promotional products") | Highest volume. SF-specific variants exist. |
| **Corporate Swag** | 19 | 1,000 ("corporate swag") | Core offering. Includes vendor-intent queries. |
| **Event Giveaways** | 26 | 480 (multiple) | Trade shows, conferences, conventions. |
| **Corporate Gifts** | 19 | 660 ("business gifts") | Client & customer gifting. |
| **Employee Recognition Gifts** | 23 | 440 ("award for recognition") | Appreciation, incentives, milestones. |
| **Onboarding & Employee Recognition** | 13 | 590 ("new employee welcome gift") | Welcome kits, new hire swag. |
| **Kitting and Packaging Solutions** | 21 | 590 (multiple) | Assembly, fulfillment, warehouse services. |
| **Corporate Web Stores** | 8 | 260 ("online company stores") | Internal stores, ecommerce. |
| **Live Printing** | 8 | 320 ("live print" / "live printing") | On-site activations, mobile printing. |
| **Branded Merchandise** | 8 | 590 ("personalised corporate merchandise") | General branded items. |
| **Homepage** | 7 | 390 ("corporate give aways") | Brand merchandising general terms. |
| **Integration** | 4 | — | Workday, HRIS, Salesforce, CRM. No search data. |
| **Logistics** | 7 | — | Global fulfillment, inventory, shipping. No search data. |
| **Onboarding** | 3 | — | Automated kits, remote onboarding. No search data. |
| **Recognition** | 8 | — | Automated gifts, milestones, peer recognition. No search data. |
| **Social Impact** | 9 | — | B-Corp, eco-friendly, fair-trade, mission-driven. No search data. |
| **Tech / Automation** | 14 | — | SSO, API, e-wallet, headless commerce. No search data. |
| **Turnkey** | 5 | — | White-glove, end-to-end, 3PL. No search data. |

### Keyword Tiers (by priority)

**Tier 1 — High volume, proven demand (generate pages first):**
- custom promotional products (3,600)
- corporate swag (1,000)
- business gifts (660)
- new employee welcome gift (590)
- kitting and assembly / kitting services / kitting and fulfillment (590 each)
- personalised corporate merchandise (590)
- convention giveaways / giveaways for conferences / swag for trade shows (480 each)
- custom branded merchandise / branded items for companies (480 each)
- custom business swag / swag merchandise (480)
- assembly and kitting services (480)

**Tier 2 — Medium volume, good intent:**
- award for recognition (440)
- company branded swag (390)
- corporate giveaways (390)
- fulfillment kitting services (390)
- live printing / live print (320)
- new hire welcome kit (320)
- personalized employee appreciation gifts (320)
- promotional gifts for employees (320)
- kitting companies (320)
- imprint promotional items (320)

**Tier 3 — Long-tail, low competition (easy wins):**
- All keywords with difficulty ≤10 and search vol > 0
- SF-specific terms (promotional products san francisco, swag san francisco)
- Integration-specific terms (no volume data but high commercial intent)
- Social impact terms (differentiator content)

### Search Intent Breakdown

| Intent | Count | Strategy |
|---|---|---|
| **Commercial (C)** | ~100 | Product/service landing pages — primary target |
| **Informational (I)** | ~40 | Guide-style pages with strong CTAs |
| **Transactional (T)** | ~15 | Shop/catalog pages |
| **Local (L)** | ~50 | Location-specific landing pages |
| **Navigational (N)** | ~10 | Brand/vendor comparison pages |

---

## Content Generation Architecture

### Input

```
keywords.csv          — 221 seed keywords (provided)
config.json           — dimensions to cross (industries, locations, products, use cases)
```

### Dimension Matrix

| Dimension | Examples | Est. Count |
|---|---|---|
| **Keywords** | 221 from keyword research (grouped by category) | 221 |
| **Industries** | Healthcare, Tech, Education, Finance, Nonprofits, Real Estate, Legal, Hospitality, Retail, Government | 10-15 |
| **Locations** | **San Francisco**, **New York City**, **Los Angeles** (primary targets) | 3 (+ sub-areas) |
| **Product Types** | Drinkware, Apparel, Bags, Tech Accessories, Eco-Friendly, Stationery, Headwear, Socks | 8-10 |
| **Use Cases** | Trade Shows, Employee Onboarding, Client Gifting, Holiday Gifts, Recruiting Events, Campus Fairs | 6-8 |

### Page Generation Strategy

Not all keywords should be crossed with all dimensions. Recommended approach:

**Group A — Keyword-only pages (~100 pages)**
One page per unique keyword cluster (dedup near-synonyms). E.g.:
- `/custom-promotional-products/`
- `/corporate-swag/`
- `/kitting-and-fulfillment-services/`

**Group B — Keyword × Location (~200-400 pages)**
Top 50-80 keywords × 3 primary cities (+ sub-areas). E.g.:
- `/custom-promotional-products-san-francisco/`
- `/corporate-swag-new-york/`
- `/kitting-services-los-angeles/`

Sub-area variants for deeper local SEO:
- **San Francisco**: Bay Area, Silicon Valley, South Bay, East Bay, Peninsula
- **New York City**: Manhattan, Brooklyn, Midtown, Financial District
- **Los Angeles**: Downtown LA, West LA, Santa Monica, Hollywood, Orange County

**Group C — Keyword × Industry (~150-300 pages)**
Top 20-30 keywords × 10 industries. E.g.:
- `/custom-promotional-products-healthcare/`
- `/corporate-swag-for-tech-companies/`
- `/employee-welcome-gifts-education/`

**Group D — Keyword × Location × Industry (~100-200 high-value pages)**
Top 10 keywords × 3 cities × 5 industries. E.g.:
- `/corporate-swag-san-francisco-tech/`
- `/employee-welcome-gifts-new-york-finance/`
- `/promotional-products-los-angeles-healthcare/`

**Group E — Niche long-tail pages (~50 pages)**
Integration, automation, social impact keywords (standalone). E.g.:
- `/salesforce-integrated-gifting/`
- `/b-corp-certified-swag-vendor/`
- `/automated-employee-onboarding-kits/`

**Estimated total: 600-1,050 pages**

### Processing Pipeline

```
INPUT (keywords + dimensions)
    │
    ▼
BUILD COMBINATION MATRIX
    │  keyword × industry × location × product × use_case
    │  (with smart filtering to avoid nonsensical combos)
    │
    ▼
GENERATE CONTENT (per page)
    │  Option A: Claude API (structured JSON output) — highest quality
    │  Option B: Template-based variable substitution — free, faster
    │  Option C: Hybrid — template structure + AI body sections
    │
    ▼
VALIDATE
    │  • Character limits (meta_title ≤60, meta_description ≤155, etc.)
    │  • SEO checks (keyword in H1, meta title, meta description)
    │  • Uniqueness scoring (no duplicate content across pages)
    │  • Keyword density
    │
    ▼
OUTPUT: import-ready CSV
    │  Columns: post_title, post_name (slug), post_status, + all ACF fields
    │
    ▼
IMPORT via WP All Import → pages rendered by Elementor template
```

### URL Structure Options

```
Option A: /custom-water-bottles-healthcare-san-francisco/
Option B: /industries/healthcare/custom-water-bottles/
Option C: /san-francisco/custom-water-bottles-healthcare/
```

---

## Brand Voice Guidelines (derived from existing pages)

- **Tone**: Professional but warm, confident without being pushy
- **Structure**: Short paragraphs + bullet points for scannability
- **Bold text**: Used to emphasize pain points and key differentiators
- **Social mission**: Always woven in — fair-chance employment, sustainability, eco-friendly
- **CTA language**: Action-oriented ("Explore", "Book", "Plan", "View", "Shop")
- **Headlines**: Benefit-driven, not feature-driven ("Make Every Candidate Touchpoint Unforgettable" not "Our Recruiting Products")
- **FAQ style**: Title Case questions, concise 40-60 word answers

## Key Company Facts (for stats & content)

- Based in San Francisco Bay Area
- ~36 years in business (founded ~1990)
- Social enterprise: fair-chance employment for formerly incarcerated, people in recovery, underrepresented communities
- Eco-friendly and sustainable products
- Services: custom branded merch, live printing, ecommerce stores, kitting, fulfillment, warehousing
- Major clients include: Canva, eBay, Grafana, Oracle, TechCrunch, Airbnb, Lyft, Asana, Adobe, Dropbox, JUUL, PAX

---

## Next Steps

- [ ] Receive keyword list from user
- [ ] Confirm URL structure preference
- [ ] Confirm import tool (WP All Import Pro?)
- [ ] Choose content generation approach (A/B/C)
- [ ] Build generator script
- [ ] Generate sample batch (5-10 pages) for review
- [ ] Scale to full production run
