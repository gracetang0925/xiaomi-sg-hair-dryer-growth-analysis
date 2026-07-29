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

