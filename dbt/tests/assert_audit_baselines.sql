with actual as (
    select * from {{ ref('mart_executive_kpis') }}
)

select *
from actual
where
    mql_count != 8000
    or observed_converted_sellers != 842
    or observed_activated_sellers != 379
    or mature_sellers_30d != 760
    or activated_sellers_30d != 127
    or mature_sellers_60d != 724
    or activated_sellers_60d != 234
    or mature_sellers_90d != 667
    or activated_sellers_90d != 289
