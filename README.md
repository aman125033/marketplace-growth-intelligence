# Marketplace Growth & Revenue Intelligence

An end-to-end analytics product connecting seller acquisition, observed conversion,
activation, and marketplace value using public Olist data.

**Project owner:** Aman Sachdeva  
**Role:** Independent Project | Growth Analytics Lead and Solution Owner  
**Google Cloud project:** `marketplace-growth-aman-2026`

## Executive question

Which seller-acquisition sources produce sellers who convert, activate, and generate
sustainable marketplace value—and where should leadership focus next?

The governed measurement journey is:

**MQL → observed conversion → observed activation → orders → item GMV → seller quality**

## Why this is a leadership analytics project

This repository is designed as an analytics product rather than a one-off notebook.
It includes:

- An executive business charter and governed KPI definitions
- Reproducible BigQuery ingestion and reconciliation
- Modular dbt transformations and automated tests
- Mature-cohort logic for 30-, 60-, and 90-day activation
- Executive marts for funnel, channel quality, seller activation, and marketplace value
- Transparent limitations, data-quality exceptions, and decision rules

## Validated baseline

| Measure | Audited result |
|---|---:|
| Marketing-qualified leads | 8,000 |
| Observed closed sellers | 842 |
| Observed MQL-to-close conversion | 10.5% |
| Closed sellers found in commerce data | 380 |
| Sellers with an eligible post-win order | 379 |
| Median lead-to-close time | 14.7 days |
| Reliable commerce cutoff | 2018-08-31 |

See the [project charter](docs/project_charter.md) for the complete scope, audit,
measurement policy, and limitations.

## Architecture

```mermaid
flowchart TD
    A["Public Olist CSV files"] --> B["BigQuery raw"]
    B --> C["dbt staging"]
    C --> D["Executive marts"]
    D --> E["Tableau dashboard"]
    D --> F["Python scenario model"]
    E --> G["Portfolio case study"]
    F --> G
```

## Repository structure

```text
.
├── config/                 # Source manifest and governed KPI definitions
├── data/                   # Ignored source archives and extracted CSV files
├── dbt/                    # BigQuery transformations, tests, and documentation
├── docs/                   # Charter, setup guide, and decision records
├── scripts/                # Extraction, validation, dataset creation, and ingestion
└── .github/workflows/      # Reproducibility checks
```

## Quick start

Prerequisites: Python 3.11+, Google Cloud CLI, an authenticated Google account with
BigQuery permissions, and billing enabled for the Google Cloud project.

```bash
git clone https://github.com/aman125033/marketplace-growth-intelligence.git
cd marketplace-growth-intelligence
make setup
```

Place the two unchanged Kaggle ZIP files in `data/source/`:

- `Brazilian E-Commerce Public Dataset.zip`
- `Marketing Funnel by Olist.zip`

Then run:

```bash
make extract
make validate
gcloud auth application-default login
make create-datasets
make load-raw
make dbt-build
```

The source files and credentials are intentionally excluded from version control.
Detailed instructions are in [docs/setup_guide.md](docs/setup_guide.md).

## Measurement safeguards

- Unmatched MQLs are “not converted in the observed dataset,” not definitive losses.
- Seller activation requires an eligible order on or after the deal-win date.
- Item GMV is merchandise value, not platform revenue or profit.
- Activation denominators include only cohorts with a fully observable horizon.
- September–October 2018 transaction records are retained but excluded from mature
  cohort measurement because the data tail is incomplete.
- CAC and ROAS are out of scope because marketing spend is unavailable.

## Current status

- [x] Source-data audit and business charter
- [x] Repository and cloud configuration scaffold
- [x] Raw-data extraction, validation, and ingestion workflows
- [x] Initial dbt staging and executive mart definitions
- [ ] Execute authenticated BigQuery load
- [ ] Reconcile cloud models to audit baselines
- [ ] Complete driver analysis and scenario modeling
- [ ] Build and publish Tableau executive dashboard
- [ ] Publish website case study and LinkedIn launch

## Data attribution

This independent project uses the public Olist marketing-funnel and Brazilian
e-commerce datasets. The data is anonymized and used for educational and portfolio
purposes. This project is not affiliated with Olist or any employer.
