# Xiaomi Singapore Hair Dryer E-commerce Growth Analysis

> Independent GitHub case study · Singapore · Public-data snapshot collected on 29 July 2026  
> This is not an official Xiaomi project and does not use Xiaomi internal data.

## Executive summary

This project explores how Xiaomi could strengthen the e-commerce positioning of its hair-dryer portfolio in Singapore across official web, marketplace, and social-commerce touchpoints.

The case combines:

- a structured portfolio map of **4 Xiaomi hair-dryer models**;
- a public market snapshot of **12 listings across 5 brands**;
- a listing and consumer-decision audit;
- a proposed **“3-Minute Morning Reset”** campaign;
- a measurable funnel from impressions to GMV;
- a reproducible, dependency-free Python analysis.

![Observed price ladder](outputs/price_ladder.svg)

## How I approached the problem

I treated the case as an operating decision rather than a copywriting exercise:

1. separate observed facts, derived values, and planning assumptions;
2. locate the conversion friction before proposing content;
3. give each SKU one clear role in the portfolio;
4. translate specifications into consumer situations without creating new claims;
5. choose controllable levers across assortment, listing, content, creator, promotion, and service;
6. define the test, diagnostic KPIs, and repeat/stop/iterate decision before launch.

![My thinking path](outputs/thinking_loop.svg)

The full first-person reasoning is documented in [reports/thinking_framework.md](reports/thinking_framework.md).

## Business question

How can Xiaomi:

1. make each hair-dryer SKU easier to understand and choose;
2. improve click-through and product-page conversion;
3. use short-form video, creators, and marketplace promotions together;
4. protect trust when marketplace listings show mixed model names, plugs, warranty terms, and seller types?

## Scope and evidence standard

The project uses only public information:

- Xiaomi Singapore product and campaign pages for product facts;
- public Shopee Singapore category/store pages for a dated market snapshot;
- explicit assumptions for the campaign model.

Observed facts, derived calculations, and planning assumptions are separated throughout the repository. Prices and marketplace signals are volatile and must not be treated as current official prices after the collection date.

## Key findings

### 1. Xiaomi has a strong value-to-mid-market position

The observed Xiaomi listings fall mainly between **S$22.90 and S$65.90**, while the sampled high-speed competitors move from Laifen at about **S$94–119** to Dyson above **S$398**. This suggests a defendable position for shoppers who want high-speed drying and temperature control without entering the premium price tier.

![Observed brand price ranges](outputs/brand_price_ranges.svg)

### 2. The portfolio has clear use cases, but the decision path can be simpler

| Product | Best-fit job to be done | Hero proof point | Suggested role |
|---|---|---|---|
| Xiaomi High-speed Ionic Hair Dryer | Fast weekday drying | 110,000 rpm, 62 m/s airflow, temperature checks 100 times/s | Campaign hero |
| Xiaomi Water Ionic Hair Dryer H500 | Frizz and hydration care | Double water-ion positioning, 20 m/s airflow | Hair-care upgrade |
| Mi Ionic Hair Dryer H300 | Compact daily care | 20 m/s airflow, 57°C temperature control | Mid-range alternative |
| Xiaomi Compact Hair Dryer H101 | Travel, dorm, gym | Foldable design, 15 m/s airflow | Entry/traffic SKU if stocked |

The current portfolio can be presented as a use-case ladder rather than a specification list:

`Travel & entry → Everyday care → High-speed hero → Hydration upgrade`

![Portfolio strategy map](outputs/portfolio_strategy_map.svg)

### 3. Channel trust is part of conversion

The public marketplace snapshot contains mixed labels such as “UK”, “GB”, H500/H501, official/authorised/other sellers, and wide price ranges. A high-intent buyer may still hesitate if plug type, warranty, model identity, shipping origin, or return terms are unclear.

Recommended trust block above the fold:

- Singapore-compatible voltage and plug;
- model number and included accessories;
- local warranty/authorised seller status;
- delivery promise and returns;
- one concise product-selection guide.

![Consumer journey and conversion friction](outputs/consumer_journey.svg)

### 4. Technical specifications need a consumer story

The proposed creative system translates specifications into jobs:

- **62 m/s airflow** → “get ready faster”;
- **100 temperature checks/s** → “fast drying without relying on uncontrolled heat”;
- **about 400 g** → “comfortable for long hair and daily use”;
- **negative ions / water ions** → “reduce static and frizz in humid routines”;
- **foldable H101** → “dorm, gym, and short-trip convenience”.

### 5. H101 should be used only when stock is confirmed

The Xiaomi Singapore public category page showed H101 as out of stock at collection time. A campaign should not build traffic around an unavailable entry SKU. The model remains in the portfolio map, but the campaign plan treats restocking as a launch gate.

## Proposed campaign

### “3-Minute Morning Reset”

**Objective:** position Xiaomi High-speed Ionic Hair Dryer as the accessible high-speed choice for busy Singapore routines.

**Primary audience**

- students and young professionals;
- long- or medium-length hair users;
- consumers concerned about humidity, frizz, heat damage, and morning time;
- value-conscious shoppers considering Laifen, Philips, or Dyson.

**SKU roles**

- Hero: Xiaomi High-speed Ionic Hair Dryer
- Hair-care upgrade: H500
- Mid-range alternative: H300
- Traffic/portable SKU: H101, only after stock confirmation

**Creative sequence**

1. Three-minute shoulder-length hair test.
2. Humidity/frizz before-and-after routine.
3. 400 g “long-hair arm fatigue” demonstration.
4. Temperature-control explanation using a simple heat-risk visual.
5. “Which Xiaomi dryer fits me?” four-SKU selector.

**Channel roles**

| Channel | Role | Core asset | Primary KPI |
|---|---|---|---|
| TikTok Shop | Discovery and proof | Shoppable short video, creator demos, LIVE clips | CTR, product views, orders |
| Shopee | Search and conversion | Hero image, trust block, comparison chart, vouchers | Search CTR, CVR, GMV |
| Lazada | Campaign reach | Consistent PDP and campaign participation | Product views, CVR |
| mi.com/sg | Product authority | Complete product facts and model selection | Outbound shop clicks |

![Fourteen-day campaign timeline](outputs/campaign_timeline.svg)

The full execution plan is in [reports/campaign_plan.md](reports/campaign_plan.md).

## KPI framework

```mermaid
flowchart LR
  A[Impressions] --> B[Product clicks]
  B --> C[Product-page visitors]
  C --> D[Add to cart]
  D --> E[Orders]
  E --> F[GMV]
  E --> G[Returns and reviews]
```

Decision rules:

- high impressions + low CTR → improve hero image, title, price cue, or creator hook;
- high CTR + low add-to-cart → improve PDP clarity, trust, reviews, and SKU selection;
- high add-to-cart + low order conversion → review shipping, delivery time, discount stacking, and checkout friction;
- healthy orders + high returns → audit product expectation, plug/model clarity, and quality issues.

![KPI diagnostic tree](outputs/kpi_diagnostic_tree.svg)

The scenario model is illustrative rather than predictive. Edit [data/scenario_assumptions.json](data/scenario_assumptions.json) to test alternative inputs.

![Scenario funnel](outputs/scenario_funnel.svg)

## Repository structure

```text
.
├── README.md
├── README_CN.md
├── data
│   ├── market_snapshot.json
│   ├── product_portfolio.json
│   └── scenario_assumptions.json
├── outputs
│   ├── analysis_summary.json
│   ├── brand_price_ranges.svg
│   ├── campaign_timeline.svg
│   ├── consumer_journey.svg
│   ├── kpi_diagnostic_tree.svg
│   ├── portfolio_strategy_map.svg
│   ├── price_ladder.svg
│   ├── scenario_funnel.svg
│   └── thinking_loop.svg
├── reports
│   ├── campaign_plan.md
│   ├── executive_summary.md
│   ├── methodology.md
│   ├── resume_blurb.md
│   └── thinking_framework.md
└── src
    └── analyze.py
```

## Reproduce the analysis

No third-party Python packages are required.

```bash
python3 src/analyze.py
```

The script:

1. validates the JSON datasets;
2. calculates brand price ranges and medians;
3. groups listings into price bands;
4. calculates baseline and campaign funnel scenarios;
5. regenerates eight SVG decision visuals and the JSON summary.

## Limitations

- The marketplace sample is directional, not a census.
- Search pages mix official, authorised, and other sellers.
- Public prices, ratings, sales, stock, vouchers, and rankings change frequently.
- Lazada and TikTok Shop listing values were not included because stable public verification was unavailable during collection.
- The campaign funnel uses transparent planning assumptions, not historical Xiaomi performance.
- Product claims remain subject to the qualifications and test conditions on Xiaomi’s official pages.

## Source index

See [reports/methodology.md](reports/methodology.md) for the full source register, collection rules, and field definitions.

## Author

Grace Tang · Independent e-commerce growth case study for portfolio and recruitment use.
