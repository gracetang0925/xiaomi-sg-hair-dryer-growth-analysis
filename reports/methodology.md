# Methodology and source register

## Collection date

29 July 2026, Asia/Shanghai.

## Data classes

### Observed facts

Directly visible on public Xiaomi Singapore or Shopee Singapore pages at collection time.

### Derived values

Calculated from observed data, such as brand minimum, maximum, median, and price-band counts.

### Planning assumptions

Hypothetical campaign inputs stored in `data/scenario_assumptions.json`. They are used to demonstrate analysis logic and are not performance claims.

## Source register

### Xiaomi Singapore

1. Hair-dryer category  
   https://www.mi.com/sg/product-list/personal-care/hair-dryer/
2. Personal-care category  
   https://www.mi.com/sg/product-list/personal-care/
3. Xiaomi High-speed Ionic Hair Dryer  
   https://www.mi.com/sg/product/xiaomi-high-speed-ionic-hair-dryer/
4. High-speed Ionic Hair Dryer specifications  
   https://www.mi.com/sg/product/xiaomi-high-speed-ionic-hair-dryer/specs/
5. Xiaomi Water Ionic Hair Dryer H500  
   https://www.mi.com/sg/product/xiaomi-water-ionic-hair-dryer-h500/
6. Mi Ionic Hair Dryer H300  
   https://www.mi.com/sg/product/mi-ionic-hair-dryer-h300/
7. Xiaomi Compact Hair Dryer H101  
   https://www.mi.com/sg/product/xiaomi-compact-hair-dryer-h101/
8. Xiaomi Singapore 6.6 campaign page  
   https://www.mi.com/sg/event/66-mega-sale/

### Shopee Singapore public pages

9. Xiaomi hair-dryer search/list page  
   https://shopee.sg/list/Xiaomi/hairdryer
10. Xiaomi SG WNP Authorised Store public page  
    https://shopee.sg/xiaomiflagshipstorewnp
11. Hair-dryer category search  
    https://shopee.sg/search?category=11012301&keyword=hair+dryer&page=1&sortBy=relevancy
12. Philips hair-dryer list  
    https://shopee.sg/list/Philips/Hair%20Dryer
13. Dyson Official Store public page  
    https://shopee.sg/shop/328875964

## Sampling rules

- One row represents one visible listing or product result.
- Price is recorded in SGD exactly as shown in the public result at collection time.
- A “k+ sold” value is converted to its conservative lower bound; for example, 7k+ becomes 7,000.
- Missing values remain `null`; they are not imputed.
- Listings are labelled by the seller context visible in the source.
- The sample intentionally includes multiple seller types because channel ambiguity is part of the consumer decision problem.

## Exclusions

- Lazada listing pages were unstable/inaccessible through public verification at collection time.
- TikTok Shop listing values were not reliably visible without account- or region-specific access.
- No internal Xiaomi, Shopee, Lazada, TikTok, seller, advertising, margin, or inventory data is used.
- No customer-level or personal data is collected.

## Analytical method

The Python script:

1. validates required fields and non-negative prices;
2. calculates count, minimum, maximum, and median price by brand;
3. assigns listings to four price bands;
4. computes campaign funnel stages using explicit rate assumptions;
5. outputs machine-readable JSON and accessible SVG charts.

## Reproducibility

Run:

```bash
python3 src/analyze.py
```

To update the project:

1. record a new collection date;
2. replace or add marketplace observations;
3. keep a direct source URL per row;
4. distinguish public observation from assumption;
5. regenerate outputs;
6. describe material changes in the README.

