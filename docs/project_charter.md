# Marketplace Growth & Revenue Intelligence

## Project Charter and Source-Data Audit — Version 1

**Project owner:** Aman Sachdeva  
**Role positioning:** Independent Project | Growth Analytics Lead and Solution Owner  
**Portfolio level:** Mid-to-senior analytics leadership  
**Data sources:** Public Olist marketing-funnel and Brazilian e-commerce datasets  
**Audit date:** July 26, 2026

## 1. Executive purpose

Design an end-to-end analytics product that helps marketplace leadership determine:

1. Which seller-acquisition sources generate converted sellers?
2. How quickly do leads convert into closed sellers?
3. Which closed sellers activate and produce marketplace value?
4. Which sources, seller segments, and cohorts generate the strongest 30-, 60-, and 90-day outcomes?
5. Where should leadership focus acquisition, sales, and seller-onboarding resources?

The primary measurement journey is:

**Marketing-qualified lead → observed conversion → observed seller activation → orders → item GMV → seller quality**

This is a public-data simulation of growth analytics, CRM funnel measurement, KPI governance, executive reporting, and analytics automation. It does not reproduce any employer's data, formulas, or internal reporting.

## 2. Leadership scenario

> As the Growth Analytics Lead for a digital marketplace, establish a governed measurement system connecting seller acquisition with conversion, activation, and downstream marketplace value. Use the system to identify funnel leakage, evaluate source quality, surface performance risks, and recommend where leadership should act.

## 3. Validated source inventory

### Marketing funnel

| Table | Rows | Grain | Primary key |
|---|---:|---|---|
| Marketing-qualified leads | 8,000 | One row per MQL | `mql_id` |
| Closed deals | 842 | One row per observed closed seller | `mql_id`; `seller_id` is also unique |

### Marketplace commerce

| Table | Rows | Grain | Key |
|---|---:|---|---|
| Orders | 99,441 | One row per order | `order_id` |
| Order items | 112,650 | One row per item line | `order_id` + `order_item_id` |
| Payments | 103,886 | One row per payment sequence | `order_id` + `payment_sequential` |
| Reviews | 99,224 | One review record | Do not assume `review_id` or `order_id` is unique |
| Customers | 99,441 | One row per order-level customer ID | `customer_id` |
| Sellers | 3,095 | One row per transacting seller | `seller_id` |
| Products | 32,951 | One row per product | `product_id` |
| Geolocation | 1,000,163 | Multiple coordinates per ZIP prefix | Aggregate before joining |
| Category translation | 71 | One row per Portuguese category | `product_category_name` |

## 4. Relationship validation

| Validation | Result | Decision |
|---|---:|---|
| Closed deals matching the MQL table | 842 of 842 | Lead-to-close analysis is valid |
| Observed MQL conversion | 842 of 8,000 (10.5%) | Call this “observed conversion,” not final win/loss |
| Closed sellers matching seller/order data | 380 of 842 (45.1%) | Downstream analysis is possible, with coverage disclosure |
| Closed sellers with a post-win eligible order | 379 | Use as observed activated sellers |
| Closed sellers with an order before the win date | 0 | Timing direction is analytically consistent |
| Order items matching orders, sellers, and products | 100% | Item-level GMV joins are structurally sound |
| Orders matching customers | 100% | Customer and regional analysis is structurally sound |

The 462 closed sellers not found in the order-item data cannot be labeled definitively as failed sellers. They will be described as **“not observed as activated within the available commerce data.”**

## 5. Date coverage and observation policy

| Event | Observed range |
|---|---|
| MQL first contact | June 14, 2017–May 31, 2018 |
| Deal won | December 5, 2017–November 14, 2018 |
| Order purchase | September 4, 2016–October 17, 2018 |

Commerce volume is complete through August 2018, with 6,512 orders in that month. It falls to only 16 orders in September and 4 in October. Therefore:

- **Reliable commerce cutoff:** August 31, 2018
- September and October order records remain in the raw layer but are treated as incomplete tail data.
- A seller is eligible for a 30-, 60-, or 90-day KPI only when the entire measurement window ends on or before August 31, 2018.
- Deals closed too late to complete a measurement window are right-censored and excluded from that horizon's denominator.

Using the reliable cutoff:

| Horizon | Mature closed-seller cohort | Observed activated sellers | Observed activation rate |
|---|---:|---:|---:|
| 30 days | 760 | 127 | 16.7% |
| 60 days | 724 | 234 | 32.3% |
| 90 days | 667 | 289 | 43.3% |

These are audit baselines, not final dashboard conclusions.

## 6. KPI framework

### A. Acquisition

- MQLs
- MQL mix by origin
- MQLs by landing page
- Month-over-month MQL trend
- Share of MQLs with missing origin

### B. Conversion and pipeline

- Observed converted sellers
- Observed MQL-to-close conversion rate
- Median and percentile time to close
- Conversion by origin, landing page, business segment, lead type, SDR, and sales representative
- Conversion-cohort maturity and incomplete observation flags

The baseline median time to close is 14.7 days; the mean is 49.1 days, indicating a long right tail. One record has a win date approximately 1.2 days before first contact and will be quarantined as a date exception rather than silently corrected.

### C. Seller activation

- Observed activated seller
- Days from win to first eligible order
- 30-, 60-, and 90-day activation rate
- Closed sellers not observed in transactions
- Activation by acquisition origin, seller segment, and cohort

**Activation definition:** The seller's first order purchased on or after `won_date` with an eligible operational status. Eligible statuses are `approved`, `invoiced`, `processing`, `shipped`, and `delivered`. Canceled and unavailable orders do not qualify.

### D. Marketplace value and seller quality

- Item GMV
- Freight value, reported separately
- Orders per activated seller
- Average order value
- 30-, 60-, and 90-day seller item GMV
- Seller cohort performance
- Repeat ordering and seller concentration
- Product-category and seller-region performance

**Value definition:** Item GMV is the sum of `order_items.price`. It represents merchandise value, not Olist revenue or profit. Freight is excluded from item GMV and analyzed separately.

### E. Customer and operations

- Unique customers using `customer_unique_id`
- Repeat-customer rate
- Delivery cycle time
- Late-delivery rate
- Review score
- Product-category and customer-region performance

`customer_id` is order-specific. Repeat-customer analysis must use `customer_unique_id`; 2,997 unique customers have more than one customer record.

## 7. Data-quality rules

### High-priority controls

1. Quarantine the one deal with `won_date < first_contact_date`.
2. Aggregate geolocation to one row per ZIP prefix before any join to prevent row multiplication.
3. Deduplicate or aggregate reviews at the order grain before joining; 547 orders have multiple review rows.
4. Preserve payments at their native one-to-many grain; aggregate by order before comparison with order-item value.
5. Keep canceled and unavailable orders outside activation and realized-GMV metrics.
6. Retain records after August 31, 2018 but flag them as incomplete observation-period data.
7. Use Portuguese-to-English category mapping and label the 610 products with missing category as `unknown`.
8. Reconcile model outputs to raw source counts at every layer.

### Fields not suitable as primary modeling inputs

- `has_company`: populated for only 63 closed deals
- `has_gtin`: populated for only 64 closed deals
- `average_stock`: populated for only 66 closed deals
- `declared_product_catalog_size`: populated for only 69 closed deals
- `declared_monthly_revenue`: zero for 797 of 842 deals and has a 50,000,000 maximum

These fields may be profiled but should not drive executive recommendations or an activation model without explicit reliability treatment.

## 8. Approved analytical scope

### In scope

- Source and landing-page acquisition performance
- Observed lead-to-close conversion
- Funnel velocity
- SDR and sales-representative benchmarking with minimum-volume thresholds
- Seller activation and cohort maturity
- 30-, 60-, and 90-day item GMV
- Seller, category, and regional quality
- Operational experience, delivery, and review performance
- Executive KPI scorecard and business-review narrative
- Scenario modeling for conversion or activation improvement
- Automated data-quality checks and reproducible transformations

### Out of scope

- CAC, ROAS, or marketing ROI because spend is unavailable
- Profit, margin, or Olist-recognized revenue
- Definitive “lost opportunity” classification
- Causal attribution of source or representative performance
- Lifetime value beyond the observed data window
- Claims that unmatched closed sellers definitively failed to activate

## 9. Architecture and governed data layers

### Raw layer

All 11 CSVs loaded unchanged, with ingestion metadata and source filenames.

### Staging layer

- Type casting and standardized field names
- Date parsing
- Status and category normalization
- Missing-value flags
- No destructive removal of source records

### Core layer

- `dim_date`
- `dim_seller`
- `dim_customer`
- `dim_product`
- `dim_channel`
- `fct_marketing_leads`
- `fct_closed_deals`
- `fct_orders`
- `fct_order_items`

### Analytics marts

- `mart_growth_funnel`
- `mart_channel_quality`
- `mart_seller_activation`
- `mart_seller_cohorts`
- `mart_marketplace_value`
- `mart_customer_operations`
- `mart_executive_kpis`
- `mart_data_quality_exceptions`

## 10. Executive outputs

1. **Executive Overview:** acquisition, conversion, activation, item GMV, risks, and recommended actions
2. **Acquisition & Funnel:** sources, landing pages, conversion, velocity, and sales-team performance
3. **Seller Activation & Cohorts:** first-order timing and 30-/60-/90-day outcomes
4. **Marketplace Value & Operations:** seller/category/region value, delivery, and reviews
5. **Two-page Executive Business Review:** what changed, why, risks, opportunities, and actions
6. **Scenario model:** estimated additional activated sellers and item GMV from a defined improvement; clearly labeled non-causal

## 11. Senior-level success criteria

The project is complete only when it:

- Answers specific leadership decisions rather than merely displaying charts.
- Separates source volume, conversion, activation, and downstream seller value.
- Documents definitions, denominators, maturity logic, and limitations.
- Uses modular warehouse models and automated tests.
- Reconciles executive metrics to the source data.
- Includes a concise executive narrative and prioritized actions.
- Can be reproduced from source files through documented commands.
- Is published through GitHub, Tableau Public, the portfolio website, and LinkedIn.

## 12. Immediate build sequence

1. Create the GitHub repository and local project structure.
2. Create a Google Cloud project and BigQuery datasets for raw, staging, core, and marts.
3. Load the 11 raw CSVs without transformation.
4. Add a source manifest and row-count reconciliation.
5. Initialize dbt and build staging models.
6. Implement and test the governed funnel and activation definitions.
7. Begin exploratory analysis only after the modeled metrics reconcile.

## Sources

- Olist Marketing Funnel: https://www.kaggle.com/datasets/olistbr/marketing-funnel-olist
- Brazilian E-Commerce Public Dataset: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
- Local audit sources: `Marketing Funnel by Olist.zip` and `Brazilian E-Commerce Public Dataset.zip`
