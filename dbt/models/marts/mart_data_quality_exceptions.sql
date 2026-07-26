select
    'negative_lead_to_close_interval' as exception_type,
    mql_id as record_id,
    'high' as severity,
    cast(days_to_close as string) as observed_value
from {{ ref('mart_growth_funnel') }}
where has_negative_close_interval

union all

select
    'closed_seller_not_observed_in_commerce' as exception_type,
    seller_id as record_id,
    'informational' as severity,
    cast(null as string) as observed_value
from {{ ref('mart_growth_funnel') }}
where is_observed_converted and not coalesce(is_observed_activated, false)
