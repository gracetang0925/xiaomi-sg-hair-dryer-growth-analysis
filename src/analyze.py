#!/usr/bin/env python3
"""Reproduce the Xiaomi Singapore hair-dryer market and campaign analysis.

Uses only the Python standard library. Inputs are public observations and
explicitly labelled scenario assumptions.
"""

from __future__ import annotations

import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "outputs"

BRAND_COLOURS = {
    "Xiaomi": "#FF6900",
    "Philips": "#0B5ED7",
    "Laifen": "#7A5AF8",
    "Stryv": "#22A06B",
    "Dyson": "#151A24",
}


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def validate_market(data: dict) -> list[dict]:
    listings = data.get("listings")
    if not isinstance(listings, list) or not listings:
        raise ValueError("market_snapshot.json must contain a non-empty listings array")

    required = {"brand", "product", "observed_price_sgd", "source_url"}
    for index, listing in enumerate(listings, start=1):
        missing = required - set(listing)
        if missing:
            raise ValueError(f"Listing {index} is missing fields: {sorted(missing)}")
        price = listing["observed_price_sgd"]
        if not isinstance(price, (int, float)) or price < 0:
            raise ValueError(f"Listing {index} has an invalid price")
        if not str(listing["source_url"]).startswith("https://"):
            raise ValueError(f"Listing {index} must have an HTTPS source URL")
    return listings


def price_band(price: float) -> str:
    if price < 40:
        return "Entry (<S$40)"
    if price < 100:
        return "Value / mid (S$40–99)"
    if price < 250:
        return "Premium (S$100–249)"
    return "Luxury (S$250+)"


def summarise_market(listings: list[dict]) -> dict:
    by_brand: dict[str, list[float]] = defaultdict(list)
    for listing in listings:
        by_brand[listing["brand"]].append(float(listing["observed_price_sgd"]))

    brand_summary = {}
    for brand, prices in sorted(by_brand.items()):
        brand_summary[brand] = {
            "listing_count": len(prices),
            "min_price_sgd": round(min(prices), 2),
            "median_price_sgd": round(statistics.median(prices), 2),
            "max_price_sgd": round(max(prices), 2),
        }

    band_counts = Counter(price_band(float(item["observed_price_sgd"])) for item in listings)
    return {
        "listing_count": len(listings),
        "brand_count": len(by_brand),
        "brand_summary": brand_summary,
        "price_band_counts": dict(band_counts),
    }


def funnel(values: dict) -> dict:
    impressions = int(values["impressions"])
    clicks = impressions * float(values["ctr"])
    carts = clicks * float(values["pdp_to_cart_rate"])
    orders = carts * float(values["cart_to_order_rate"])
    gmv = orders * float(values["average_order_value"])
    return {
        "impressions": impressions,
        "clicks": round(clicks, 1),
        "add_to_cart": round(carts, 1),
        "orders": round(orders, 1),
        "gmv_sgd": round(gmv, 2),
    }


def xml_escape(value: str) -> str:
    return (
        value.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def write_price_ladder(listings: list[dict], path: Path) -> None:
    ordered = sorted(listings, key=lambda item: float(item["observed_price_sgd"]))
    width = 1160
    left = 355
    right = 90
    top = 95
    row_height = 48
    chart_width = width - left - right
    max_price = max(float(item["observed_price_sgd"]) for item in ordered)
    height = top + row_height * len(ordered) + 95

    elements = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        '<title id="title">Observed Singapore hair-dryer price ladder</title>',
        '<desc id="desc">Twelve public Shopee listing observations collected on 29 July 2026, sorted by price in Singapore dollars.</desc>',
        '<rect width="100%" height="100%" fill="#F7F8FA"/>',
        '<text x="48" y="44" font-family="Arial, sans-serif" font-size="25" font-weight="700" fill="#151A24">Observed price ladder · Singapore</text>',
        '<text x="48" y="70" font-family="Arial, sans-serif" font-size="14" fill="#667085">Public-page snapshot, 29 Jul 2026 · directional, not official current pricing</text>',
    ]

    for tick in (0, 100, 250, 500, 650):
        x = left + chart_width * tick / max_price
        elements.append(
            f'<line x1="{x:.1f}" y1="{top - 10}" x2="{x:.1f}" y2="{height - 58}" stroke="#D9DEE7" stroke-width="1"/>'
        )
        elements.append(
            f'<text x="{x:.1f}" y="{height - 34}" text-anchor="middle" font-family="Arial, sans-serif" font-size="12" fill="#667085">S${tick}</text>'
        )

    for index, item in enumerate(ordered):
        y = top + index * row_height
        price = float(item["observed_price_sgd"])
        bar_width = max(4, chart_width * price / max_price)
        colour = BRAND_COLOURS.get(item["brand"], "#667085")
        label = f'{item["brand"]} · {item["product"]}'
        if len(label) > 47:
            label = label[:44] + "..."
        elements.extend(
            [
                f'<text x="48" y="{y + 21}" font-family="Arial, sans-serif" font-size="13" fill="#303846">{xml_escape(label)}</text>',
                f'<rect x="{left}" y="{y + 7}" width="{bar_width:.1f}" height="20" rx="5" fill="{colour}"/>',
                f'<text x="{min(left + bar_width + 10, width - 62):.1f}" y="{y + 22}" font-family="Arial, sans-serif" font-size="13" font-weight="700" fill="#303846">S${price:.2f}</text>',
            ]
        )

    elements.append("</svg>")
    path.write_text("\n".join(elements), encoding="utf-8")


def write_funnel_chart(baseline: dict, campaign: dict, path: Path) -> None:
    stages = [
        ("Impressions", "impressions"),
        ("Clicks", "clicks"),
        ("Add to cart", "add_to_cart"),
        ("Orders", "orders"),
    ]
    width = 1080
    height = 530
    left = 190
    chart_width = 800
    top = 92
    row_gap = 95

    elements = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        '<title id="title">Illustrative baseline and campaign funnel</title>',
        '<desc id="desc">A comparison of transparent hypothetical funnel assumptions. Not Xiaomi historical performance.</desc>',
        '<rect width="100%" height="100%" fill="#F7F8FA"/>',
        '<text x="48" y="44" font-family="Arial, sans-serif" font-size="25" font-weight="700" fill="#151A24">Illustrative campaign funnel</text>',
        '<text x="48" y="70" font-family="Arial, sans-serif" font-size="14" fill="#667085">Planning assumptions only · replace with actual Seller Center data</text>',
        '<rect x="735" y="28" width="18" height="18" rx="4" fill="#98A2B3"/>',
        '<text x="761" y="42" font-family="Arial, sans-serif" font-size="13" fill="#475467">Baseline</text>',
        '<rect x="848" y="28" width="18" height="18" rx="4" fill="#FF6900"/>',
        '<text x="874" y="42" font-family="Arial, sans-serif" font-size="13" fill="#475467">Campaign</text>',
    ]

    for index, (label, key) in enumerate(stages):
        y = top + index * row_gap
        base_value = float(baseline[key])
        campaign_value = float(campaign[key])
        scale = chart_width / max(base_value, campaign_value)
        base_width = max(3, base_value * scale)
        campaign_width = max(3, campaign_value * scale)
        elements.extend(
            [
                f'<text x="48" y="{y + 36}" font-family="Arial, sans-serif" font-size="16" font-weight="700" fill="#303846">{label}</text>',
                f'<rect x="{left}" y="{y + 4}" width="{base_width:.1f}" height="26" rx="6" fill="#98A2B3"/>',
                f'<rect x="{left}" y="{y + 38}" width="{campaign_width:.1f}" height="26" rx="6" fill="#FF6900"/>',
                f'<text x="{min(left + base_width + 8, width - 68):.1f}" y="{y + 23}" font-family="Arial, sans-serif" font-size="13" fill="#475467">{base_value:,.1f}</text>',
                f'<text x="{min(left + campaign_width + 8, width - 68):.1f}" y="{y + 57}" font-family="Arial, sans-serif" font-size="13" font-weight="700" fill="#B54708">{campaign_value:,.1f}</text>',
            ]
        )

    elements.extend(
        [
            f'<text x="48" y="{height - 42}" font-family="Arial, sans-serif" font-size="14" fill="#475467">Baseline GMV: S${baseline["gmv_sgd"]:,.2f}</text>',
            f'<text x="365" y="{height - 42}" font-family="Arial, sans-serif" font-size="14" font-weight="700" fill="#B54708">Campaign scenario GMV: S${campaign["gmv_sgd"]:,.2f}</text>',
            "</svg>",
        ]
    )
    path.write_text("\n".join(elements), encoding="utf-8")


def write_brand_price_ranges(market_summary: dict, path: Path) -> None:
    """Show the observed minimum, median, and maximum price by brand."""
    rows = sorted(
        market_summary["brand_summary"].items(),
        key=lambda item: item[1]["median_price_sgd"],
    )
    width = 1120
    height = 530
    left = 205
    right = 95
    top = 115
    row_gap = 68
    chart_width = width - left - right
    max_price = max(item["max_price_sgd"] for _, item in rows)
    axis_max = math.ceil(max_price / 100) * 100

    elements = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        '<title id="title">Observed brand price ranges in Singapore</title>',
        '<desc id="desc">Minimum, median, and maximum observed prices for five hair-dryer brands from a directional public listing sample collected on 29 July 2026.</desc>',
        '<rect width="100%" height="100%" fill="#F7F8FA"/>',
        '<text x="48" y="44" font-family="Arial, sans-serif" font-size="25" font-weight="700" fill="#151A24">Where Xiaomi sits in the sampled price ladder</text>',
        '<text x="48" y="70" font-family="Arial, sans-serif" font-size="14" fill="#667085">Line = observed range · dot = median · directional public-page sample</text>',
    ]

    for tick in range(0, axis_max + 1, 100):
        x = left + chart_width * tick / axis_max
        elements.extend(
            [
                f'<line x1="{x:.1f}" y1="{top - 22}" x2="{x:.1f}" y2="{height - 72}" stroke="#D9DEE7" stroke-width="1"/>',
                f'<text x="{x:.1f}" y="{height - 42}" text-anchor="middle" font-family="Arial, sans-serif" font-size="12" fill="#667085">S${tick}</text>',
            ]
        )

    for index, (brand, values) in enumerate(rows):
        y = top + index * row_gap
        minimum = float(values["min_price_sgd"])
        median = float(values["median_price_sgd"])
        maximum = float(values["max_price_sgd"])
        x_min = left + chart_width * minimum / axis_max
        x_median = left + chart_width * median / axis_max
        x_max = left + chart_width * maximum / axis_max
        colour = BRAND_COLOURS.get(brand, "#667085")
        elements.extend(
            [
                f'<text x="48" y="{y + 6}" font-family="Arial, sans-serif" font-size="16" font-weight="700" fill="#303846">{xml_escape(brand)}</text>',
                f'<text x="48" y="{y + 26}" font-family="Arial, sans-serif" font-size="12" fill="#667085">{values["listing_count"]} sampled listing(s)</text>',
                f'<line x1="{x_min:.1f}" y1="{y}" x2="{x_max:.1f}" y2="{y}" stroke="{colour}" stroke-width="8" stroke-linecap="round" opacity="0.45"/>',
                f'<circle cx="{x_median:.1f}" cy="{y}" r="10" fill="{colour}"/>',
                f'<text x="{x_median:.1f}" y="{y - 17}" text-anchor="middle" font-family="Arial, sans-serif" font-size="12" font-weight="700" fill="#303846">S${median:.2f}</text>',
                f'<text x="{x_min:.1f}" y="{y + 25}" text-anchor="middle" font-family="Arial, sans-serif" font-size="11" fill="#667085">{minimum:.2f}</text>',
                f'<text x="{x_max:.1f}" y="{y + 25}" text-anchor="middle" font-family="Arial, sans-serif" font-size="11" fill="#667085">{maximum:.2f}</text>',
            ]
        )

    elements.extend(
        [
            '<rect x="48" y="458" width="1024" height="43" rx="10" fill="#FFF2E8"/>',
            '<text x="68" y="485" font-family="Arial, sans-serif" font-size="14" font-weight="700" fill="#9A3412">Interpretation: Xiaomi covers entry to mid-value needs, while sampled high-speed competitors move into premium and luxury tiers.</text>',
            "</svg>",
        ]
    )
    path.write_text("\n".join(elements), encoding="utf-8")


def write_portfolio_strategy_map(products: list[dict], path: Path) -> None:
    """Turn official product facts into a qualitative SKU-role map."""
    card_content = {
        "H101": {
            "step": "01",
            "role": "TRAFFIC / PORTABLE",
            "need": "Dorm · gym · short trips",
            "proof": "Foldable · 15 m/s",
            "gate": "Restock before traffic",
        },
        "H300": {
            "step": "02",
            "role": "DAILY CARE",
            "need": "Compact everyday drying",
            "proof": "20 m/s · 57°C control",
            "gate": "Clarify exact model",
        },
        "GSHGL01LX": {
            "step": "03",
            "role": "CAMPAIGN HERO",
            "need": "Fast weekday routine",
            "proof": "62 m/s · ~406 g",
            "gate": "Lead with timed proof",
        },
        "H500": {
            "step": "04",
            "role": "HAIR-CARE UPGRADE",
            "need": "Hydration · shine · frizz",
            "proof": "Water ions · 20 m/s",
            "gate": "Explain care benefit",
        },
    }
    ordered = sorted(products, key=lambda item: card_content[item["model"]]["step"])
    width = 1280
    height = 550
    start_x = 45
    card_width = 280
    gap = 24
    card_y = 120
    card_height = 310

    elements = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        '<title id="title">Xiaomi hair-dryer portfolio strategy map</title>',
        '<desc id="desc">A qualitative use-case ladder assigning four Xiaomi hair dryers distinct traffic, daily-care, campaign-hero, and upgrade roles.</desc>',
        '<rect width="100%" height="100%" fill="#F7F8FA"/>',
        '<text x="48" y="44" font-family="Arial, sans-serif" font-size="25" font-weight="700" fill="#151A24">One portfolio, four different jobs</text>',
        '<text x="48" y="70" font-family="Arial, sans-serif" font-size="14" fill="#667085">My choice: organise SKUs by consumer decision, not by a long specification list</text>',
        f'<line x1="{start_x + 90}" y1="99" x2="{width - 75}" y2="99" stroke="#FF6900" stroke-width="3"/>',
    ]

    for index, product in enumerate(ordered):
        model = product["model"]
        content = card_content[model]
        x = start_x + index * (card_width + gap)
        is_hero = model == "GSHGL01LX"
        fill = "#FFF2E8" if is_hero else "#FFFFFF"
        stroke = "#FF6900" if is_hero else "#D9DEE7"
        elements.extend(
            [
                f'<circle cx="{x + card_width / 2:.1f}" cy="99" r="15" fill="#FF6900"/>',
                f'<text x="{x + card_width / 2:.1f}" y="104" text-anchor="middle" font-family="Arial, sans-serif" font-size="12" font-weight="700" fill="#FFFFFF">{content["step"]}</text>',
                f'<rect x="{x}" y="{card_y}" width="{card_width}" height="{card_height}" rx="16" fill="{fill}" stroke="{stroke}" stroke-width="2"/>',
                f'<text x="{x + 20}" y="{card_y + 38}" font-family="Arial, sans-serif" font-size="12" font-weight="700" fill="#B54708">{content["role"]}</text>',
                f'<text x="{x + 20}" y="{card_y + 75}" font-family="Arial, sans-serif" font-size="24" font-weight="700" fill="#151A24">{xml_escape(model)}</text>',
                f'<text x="{x + 20}" y="{card_y + 112}" font-family="Arial, sans-serif" font-size="12" fill="#667085">CONSUMER NEED</text>',
                f'<text x="{x + 20}" y="{card_y + 138}" font-family="Arial, sans-serif" font-size="15" font-weight="700" fill="#303846">{xml_escape(content["need"])}</text>',
                f'<text x="{x + 20}" y="{card_y + 178}" font-family="Arial, sans-serif" font-size="12" fill="#667085">PROOF TO SHOW</text>',
                f'<text x="{x + 20}" y="{card_y + 204}" font-family="Arial, sans-serif" font-size="15" font-weight="700" fill="#303846">{xml_escape(content["proof"])}</text>',
                f'<line x1="{x + 20}" y1="{card_y + 230}" x2="{x + card_width - 20}" y2="{card_y + 230}" stroke="#E4E7EC"/>',
                f'<text x="{x + 20}" y="{card_y + 261}" font-family="Arial, sans-serif" font-size="12" fill="#667085">OPERATING DECISION</text>',
                f'<text x="{x + 20}" y="{card_y + 287}" font-family="Arial, sans-serif" font-size="14" font-weight="700" fill="#B54708">{xml_escape(content["gate"])}</text>',
            ]
        )

    elements.extend(
        [
            '<text x="48" y="484" font-family="Arial, sans-serif" font-size="14" font-weight="700" fill="#303846">Decision logic</text>',
            '<text x="48" y="511" font-family="Arial, sans-serif" font-size="14" fill="#667085">Acquire with the right entry point → help shoppers self-select → concentrate campaign proof on one hero → offer a meaningful care upgrade.</text>',
            "</svg>",
        ]
    )
    path.write_text("\n".join(elements), encoding="utf-8")


def write_consumer_journey(path: Path) -> None:
    """Map conversion friction to an operator action at each journey stage."""
    stages = [
        ("DISCOVER", "Too many similar claims", "3-sec use-case hook", "View-through / CTR"),
        ("COMPARE", "Models feel interchangeable", "4-SKU selector", "Product-page CTR"),
        ("TRUST", "Plug, warranty, seller unclear", "Above-fold trust block", "Chat / add-to-cart"),
        ("BUY", "Price and voucher friction", "Offer + delivery clarity", "CVR / orders / GMV"),
        ("KEEP", "Expectation mismatch", "Onboarding + review loop", "Returns / rating"),
    ]
    width = 1420
    height = 575
    left = 40
    gap = 20
    card_width = 252
    card_y = 132
    card_height = 330

    elements = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        '<title id="title">Consumer journey and conversion friction map</title>',
        '<desc id="desc">Five-stage journey from discovery to retention, pairing one customer friction, one operator response, and one diagnostic KPI at each stage.</desc>',
        '<rect width="100%" height="100%" fill="#F7F8FA"/>',
        '<text x="48" y="44" font-family="Arial, sans-serif" font-size="25" font-weight="700" fill="#151A24">From consumer friction to operating action</text>',
        '<text x="48" y="70" font-family="Arial, sans-serif" font-size="14" fill="#667085">My question at every stage: what stops the next action, and which lever can I actually control?</text>',
    ]

    for index, (stage, friction, action, kpi) in enumerate(stages):
        x = left + index * (card_width + gap)
        if index < len(stages) - 1:
            elements.extend(
                [
                    f'<line x1="{x + card_width}" y1="104" x2="{x + card_width + gap - 5}" y2="104" stroke="#FF6900" stroke-width="3"/>',
                    f'<polygon points="{x + card_width + gap - 5},104 {x + card_width + gap - 15},98 {x + card_width + gap - 15},110" fill="#FF6900"/>',
                ]
            )
        elements.extend(
            [
                f'<circle cx="{x + 22}" cy="104" r="20" fill="#FF6900"/>',
                f'<text x="{x + 22}" y="109" text-anchor="middle" font-family="Arial, sans-serif" font-size="13" font-weight="700" fill="#FFFFFF">{index + 1}</text>',
                f'<text x="{x + 52}" y="110" font-family="Arial, sans-serif" font-size="15" font-weight="700" fill="#303846">{stage}</text>',
                f'<rect x="{x}" y="{card_y}" width="{card_width}" height="{card_height}" rx="16" fill="#FFFFFF" stroke="#D9DEE7"/>',
                f'<text x="{x + 18}" y="{card_y + 38}" font-family="Arial, sans-serif" font-size="12" font-weight="700" fill="#B42318">FRICTION</text>',
                f'<text x="{x + 18}" y="{card_y + 69}" font-family="Arial, sans-serif" font-size="15" font-weight="700" fill="#303846">{xml_escape(friction)}</text>',
                f'<line x1="{x + 18}" y1="{card_y + 95}" x2="{x + card_width - 18}" y2="{card_y + 95}" stroke="#E4E7EC"/>',
                f'<text x="{x + 18}" y="{card_y + 132}" font-family="Arial, sans-serif" font-size="12" font-weight="700" fill="#027A48">OPERATOR LEVER</text>',
                f'<text x="{x + 18}" y="{card_y + 163}" font-family="Arial, sans-serif" font-size="15" font-weight="700" fill="#303846">{xml_escape(action)}</text>',
                f'<line x1="{x + 18}" y1="{card_y + 190}" x2="{x + card_width - 18}" y2="{card_y + 190}" stroke="#E4E7EC"/>',
                f'<text x="{x + 18}" y="{card_y + 227}" font-family="Arial, sans-serif" font-size="12" font-weight="700" fill="#175CD3">READOUT</text>',
                f'<text x="{x + 18}" y="{card_y + 258}" font-family="Arial, sans-serif" font-size="15" font-weight="700" fill="#303846">{xml_escape(kpi)}</text>',
                f'<text x="{x + 18}" y="{card_y + 300}" font-family="Arial, sans-serif" font-size="12" fill="#667085">Use the metric to diagnose,</text>',
                f'<text x="{x + 18}" y="{card_y + 320}" font-family="Arial, sans-serif" font-size="12" fill="#667085">not just report.</text>',
            ]
        )

    elements.extend(
        [
            '<rect x="40" y="493" width="1340" height="46" rx="10" fill="#FFF2E8"/>',
            '<text x="60" y="521" font-family="Arial, sans-serif" font-size="14" font-weight="700" fill="#9A3412">Business value: fewer disconnected tactics; every content, listing, promotion, and service action is tied to a specific conversion barrier.</text>',
            "</svg>",
        ]
    )
    path.write_text("\n".join(elements), encoding="utf-8")


def write_campaign_timeline(path: Path) -> None:
    """Render the proposed fourteen-day operating rhythm."""
    phases = [
        ("SETUP", "Days -7 to -1", "#E9D7FE", "#6941C6", [
            "Verify stock, plug, warranty",
            "Freeze SKU IDs and naming",
            "Build PDP, FAQ, tracking",
            "Record 7-day baseline",
        ]),
        ("LAUNCH", "Days 1 to 3", "#FFEAD5", "#B54708", [
            "Publish hero + creator proof",
            "Activate approved offer",
            "Check stock and funnel twice/day",
            "Hold variables stable",
        ]),
        ("OPTIMISE", "Days 4 to 10", "#D1FADF", "#027A48", [
            "Weak CTR → change hook",
            "Weak ATC → improve trust",
            "Weak CVR → check offer/logistics",
            "Shift support to best pairing",
        ]),
        ("CLOSE + LEARN", "Days 11 to 14", "#D1E9FF", "#175CD3", [
            "Use final proof asset",
            "Capture source-level results",
            "Read returns and questions",
            "Write repeat / stop / test",
        ]),
    ]
    width = 1320
    height = 600
    left = 48
    gap = 18
    card_width = 288
    card_y = 150
    card_height = 336

    elements = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        '<title id="title">Fourteen-day campaign operating timeline</title>',
        '<desc id="desc">A four-phase operating plan covering setup, launch, optimisation, and close-and-learn activities.</desc>',
        '<rect width="100%" height="100%" fill="#F7F8FA"/>',
        '<text x="48" y="44" font-family="Arial, sans-serif" font-size="25" font-weight="700" fill="#151A24">14-day operating rhythm: launch is only one phase</text>',
        '<text x="48" y="70" font-family="Arial, sans-serif" font-size="14" fill="#667085">The plan separates readiness, execution, diagnosis, and learning so results can be explained.</text>',
        '<line x1="70" y1="112" x2="1240" y2="112" stroke="#98A2B3" stroke-width="3"/>',
    ]

    for index, (phase, days, fill, accent, actions) in enumerate(phases):
        x = left + index * (card_width + gap)
        elements.extend(
            [
                f'<circle cx="{x + 24}" cy="112" r="16" fill="{accent}"/>',
                f'<text x="{x + 24}" y="117" text-anchor="middle" font-family="Arial, sans-serif" font-size="12" font-weight="700" fill="#FFFFFF">{index + 1}</text>',
                f'<rect x="{x}" y="{card_y}" width="{card_width}" height="{card_height}" rx="16" fill="#FFFFFF" stroke="#D9DEE7"/>',
                f'<rect x="{x}" y="{card_y}" width="{card_width}" height="78" rx="16" fill="{fill}"/>',
                f'<rect x="{x}" y="{card_y + 62}" width="{card_width}" height="16" fill="{fill}"/>',
                f'<text x="{x + 20}" y="{card_y + 32}" font-family="Arial, sans-serif" font-size="14" font-weight="700" fill="{accent}">{phase}</text>',
                f'<text x="{x + 20}" y="{card_y + 61}" font-family="Arial, sans-serif" font-size="20" font-weight="700" fill="#151A24">{days}</text>',
            ]
        )
        for action_index, action in enumerate(actions):
            y = card_y + 118 + action_index * 52
            elements.extend(
                [
                    f'<circle cx="{x + 24}" cy="{y - 5}" r="5" fill="{accent}"/>',
                    f'<text x="{x + 40}" y="{y}" font-family="Arial, sans-serif" font-size="14" fill="#303846">{xml_escape(action)}</text>',
                ]
            )
        elements.extend(
            [
                f'<line x1="{x + 20}" y1="{card_y + 290}" x2="{x + card_width - 20}" y2="{card_y + 290}" stroke="#E4E7EC"/>',
                f'<text x="{x + 20}" y="{card_y + 318}" font-family="Arial, sans-serif" font-size="12" font-weight="700" fill="{accent}">OUTPUT: {["launch gate", "clean signal", "diagnosis", "decision log"][index]}</text>',
            ]
        )

    elements.extend(
        [
            '<text x="48" y="536" font-family="Arial, sans-serif" font-size="14" font-weight="700" fill="#303846">Operating principle</text>',
            '<text x="48" y="563" font-family="Arial, sans-serif" font-size="14" fill="#667085">Change one controllable lever at a time where possible; otherwise the team cannot explain why performance moved.</text>',
            "</svg>",
        ]
    )
    path.write_text("\n".join(elements), encoding="utf-8")


def write_kpi_diagnostic_tree(path: Path) -> None:
    """Create a metric-to-action diagnostic tree."""
    rows = [
        ("Reach", "Impressions low", "Eligibility / stock / budget", "Restore availability or distribution"),
        ("Interest", "CTR low", "Hook / hero image / price cue", "Test one creative or listing signal"),
        ("Consider", "Add-to-cart low", "Claims / comparison / trust", "Improve proof and model selection"),
        ("Purchase", "Cart-to-order low", "Offer / shipping / checkout", "Audit voucher and delivery promise"),
        ("Quality", "Returns high", "Expectation / plug / model fit", "Correct content and product setup"),
    ]
    width = 1280
    height = 690
    x_positions = [55, 275, 535, 835]
    widths = [180, 220, 260, 380]
    top = 132
    row_height = 92

    elements = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        '<title id="title">KPI diagnostic decision tree</title>',
        '<desc id="desc">A five-stage decision table linking weak funnel signals to likely causes and the next operator action.</desc>',
        '<rect width="100%" height="100%" fill="#F7F8FA"/>',
        '<text x="48" y="44" font-family="Arial, sans-serif" font-size="25" font-weight="700" fill="#151A24">Do not report the funnel—diagnose it</text>',
        '<text x="48" y="70" font-family="Arial, sans-serif" font-size="14" fill="#667085">My readout converts each weak signal into a cause hypothesis and a controlled next action.</text>',
    ]

    headers = ["STAGE", "SIGNAL", "LIKELY FRICTION", "NEXT ACTION"]
    for x, header in zip(x_positions, headers):
        elements.append(
            f'<text x="{x}" y="111" font-family="Arial, sans-serif" font-size="12" font-weight="700" fill="#667085">{header}</text>'
        )

    for index, row in enumerate(rows):
        y = top + index * row_height
        fill = "#FFF2E8" if index in (1, 2, 3) else "#FFFFFF"
        elements.extend(
            [
                f'<rect x="40" y="{y}" width="1195" height="70" rx="12" fill="{fill}" stroke="#E4E7EC"/>',
                f'<circle cx="74" cy="{y + 35}" r="15" fill="#FF6900"/>',
                f'<text x="74" y="{y + 40}" text-anchor="middle" font-family="Arial, sans-serif" font-size="12" font-weight="700" fill="#FFFFFF">{index + 1}</text>',
                f'<text x="98" y="{y + 41}" font-family="Arial, sans-serif" font-size="15" font-weight="700" fill="#303846">{row[0]}</text>',
                f'<text x="{x_positions[1]}" y="{y + 41}" font-family="Arial, sans-serif" font-size="14" font-weight="700" fill="#B42318">{xml_escape(row[1])}</text>',
                f'<text x="{x_positions[2]}" y="{y + 41}" font-family="Arial, sans-serif" font-size="14" fill="#303846">{xml_escape(row[2])}</text>',
                f'<text x="{x_positions[3]}" y="{y + 41}" font-family="Arial, sans-serif" font-size="14" font-weight="700" fill="#027A48">{xml_escape(row[3])}</text>',
            ]
        )

    elements.extend(
        [
            '<rect x="40" y="606" width="1195" height="48" rx="10" fill="#EAF2FF"/>',
            '<text x="60" y="636" font-family="Arial, sans-serif" font-size="14" font-weight="700" fill="#1849A9">Guardrail: GMV growth is not enough—review margin, cancellation, late dispatch, returns, and rating before scaling.</text>',
            "</svg>",
        ]
    )
    path.write_text("\n".join(elements), encoding="utf-8")


def write_thinking_loop(path: Path) -> None:
    """Visualise the case-study author's end-to-end reasoning loop."""
    steps = [
        ("1", "BOUND EVIDENCE", "Separate facts,\nderivations, assumptions"),
        ("2", "FRAME PROBLEM", "Where does the\npurchase journey break?"),
        ("3", "ASSIGN SKU ROLES", "One consumer job\nfor each product"),
        ("4", "CHOOSE LEVERS", "Content · listing ·\noffer · trust"),
        ("5", "RUN A TEST", "One campaign,\nclear decision rules"),
        ("6", "LEARN + ITERATE", "Repeat · stop ·\nchange one variable"),
    ]
    width = 1420
    height = 430
    left = 32
    gap = 16
    node_width = 215
    node_y = 130
    node_height = 176

    elements = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        '<title id="title">Author thinking loop for the Xiaomi Singapore case</title>',
        '<desc id="desc">A six-step reasoning process from evidence boundaries through business framing, SKU roles, controllable levers, campaign testing, and iteration.</desc>',
        '<rect width="100%" height="100%" fill="#F7F8FA"/>',
        '<text x="48" y="44" font-family="Arial, sans-serif" font-size="25" font-weight="700" fill="#151A24">My thinking path: from evidence to a decision</text>',
        '<text x="48" y="70" font-family="Arial, sans-serif" font-size="14" fill="#667085">The deliverable is not “a campaign idea”; it is a repeatable way to turn incomplete market data into a testable operating plan.</text>',
    ]

    for index, (number, label, detail) in enumerate(steps):
        x = left + index * (node_width + gap)
        is_key = index in (1, 4)
        fill = "#FFF2E8" if is_key else "#FFFFFF"
        stroke = "#FF6900" if is_key else "#D9DEE7"
        if index < len(steps) - 1:
            arrow_start = x + node_width
            arrow_end = x + node_width + gap - 3
            elements.extend(
                [
                    f'<line x1="{arrow_start}" y1="{node_y + node_height / 2}" x2="{arrow_end}" y2="{node_y + node_height / 2}" stroke="#98A2B3" stroke-width="2"/>',
                    f'<polygon points="{arrow_end},{node_y + node_height / 2} {arrow_end - 8},{node_y + node_height / 2 - 5} {arrow_end - 8},{node_y + node_height / 2 + 5}" fill="#98A2B3"/>',
                ]
            )
        elements.extend(
            [
                f'<rect x="{x}" y="{node_y}" width="{node_width}" height="{node_height}" rx="16" fill="{fill}" stroke="{stroke}" stroke-width="2"/>',
                f'<circle cx="{x + 30}" cy="{node_y + 32}" r="17" fill="#FF6900"/>',
                f'<text x="{x + 30}" y="{node_y + 38}" text-anchor="middle" font-family="Arial, sans-serif" font-size="14" font-weight="700" fill="#FFFFFF">{number}</text>',
                f'<text x="{x + 20}" y="{node_y + 78}" font-family="Arial, sans-serif" font-size="13" font-weight="700" fill="#B54708">{label}</text>',
            ]
        )
        for line_index, line in enumerate(detail.split("\n")):
            elements.append(
                f'<text x="{x + 20}" y="{node_y + 115 + line_index * 23}" font-family="Arial, sans-serif" font-size="14" fill="#303846">{xml_escape(line)}</text>'
            )

    elements.extend(
        [
            '<path d="M 1330 326 C 1330 382, 120 382, 120 326" fill="none" stroke="#FF6900" stroke-width="2" stroke-dasharray="7 6"/>',
            '<polygon points="120,326 114,338 126,338" fill="#FF6900"/>',
            '<text x="710" y="402" text-anchor="middle" font-family="Arial, sans-serif" font-size="13" font-weight="700" fill="#B54708">New evidence restarts the loop</text>',
            "</svg>",
        ]
    )
    path.write_text("\n".join(elements), encoding="utf-8")


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    market_data = load_json(DATA_DIR / "market_snapshot.json")
    product_data = load_json(DATA_DIR / "product_portfolio.json")
    scenario_data = load_json(DATA_DIR / "scenario_assumptions.json")

    listings = validate_market(market_data)
    products = product_data.get("products", [])
    if len(products) != 4:
        raise ValueError("The case study expects exactly four Xiaomi portfolio products")

    market_summary = summarise_market(listings)
    baseline = funnel(scenario_data["baseline"])
    campaign = funnel(scenario_data["campaign_scenario"])

    if baseline["orders"] <= 0 or campaign["orders"] <= 0:
        raise ValueError("Scenario must produce positive order values")
    if not math.isfinite(baseline["gmv_sgd"]) or not math.isfinite(campaign["gmv_sgd"]):
        raise ValueError("Scenario GMV must be finite")

    result = {
        "generated_from": {
            "market_snapshot": market_data["collected_on"],
            "scenario_disclaimer": scenario_data["disclaimer"],
        },
        "portfolio_product_count": len(products),
        "market_summary": market_summary,
        "funnel": {
            "baseline": baseline,
            "campaign_scenario": campaign,
            "gmv_change_pct": round(
                (campaign["gmv_sgd"] / baseline["gmv_sgd"] - 1) * 100, 1
            ),
        },
    }

    (OUTPUT_DIR / "analysis_summary.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    write_price_ladder(listings, OUTPUT_DIR / "price_ladder.svg")
    write_funnel_chart(baseline, campaign, OUTPUT_DIR / "scenario_funnel.svg")
    write_brand_price_ranges(
        market_summary, OUTPUT_DIR / "brand_price_ranges.svg"
    )
    write_portfolio_strategy_map(
        products, OUTPUT_DIR / "portfolio_strategy_map.svg"
    )
    write_consumer_journey(OUTPUT_DIR / "consumer_journey.svg")
    write_campaign_timeline(OUTPUT_DIR / "campaign_timeline.svg")
    write_kpi_diagnostic_tree(OUTPUT_DIR / "kpi_diagnostic_tree.svg")
    write_thinking_loop(OUTPUT_DIR / "thinking_loop.svg")

    print(
        "Generated analysis for "
        f'{market_summary["listing_count"]} listings, '
        f'{market_summary["brand_count"]} brands, and {len(products)} Xiaomi products.'
    )
    print(
        f'Illustrative GMV: S${baseline["gmv_sgd"]:,.2f} baseline → '
        f'S${campaign["gmv_sgd"]:,.2f} campaign scenario.'
    )


if __name__ == "__main__":
    main()
