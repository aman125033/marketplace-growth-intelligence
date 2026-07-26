select
    current_timestamp() as calculated_at_utc,
    count(*) as mql_count,
    countif(is_observed_converted) as observed_converted_sellers,
    safe_divide(countif(is_observed_converted), count(*)) as observed_conversion_rate,
    countif(is_observed_activated) as observed_activated_sellers,
    approx_quantiles(if(not has_negative_close_interval, days_to_close, null), 100)[offset(50)]
        as median_days_to_close,
    countif(is_mature_30d) as mature_sellers_30d,
    countif(is_mature_30d and is_activated_30d) as activated_sellers_30d,
    safe_divide(
        countif(is_mature_30d and is_activated_30d),
        countif(is_mature_30d)
    ) as activation_rate_30d,
    countif(is_mature_60d) as mature_sellers_60d,
    countif(is_mature_60d and is_activated_60d) as activated_sellers_60d,
    safe_divide(
        countif(is_mature_60d and is_activated_60d),
        countif(is_mature_60d)
    ) as activation_rate_60d,
    countif(is_mature_90d) as mature_sellers_90d,
    countif(is_mature_90d and is_activated_90d) as activated_sellers_90d,
    safe_divide(
        countif(is_mature_90d and is_activated_90d),
        countif(is_mature_90d)
    ) as activation_rate_90d
from {{ ref('mart_growth_funnel') }}
