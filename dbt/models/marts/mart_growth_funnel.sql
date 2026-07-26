select
    leads.mql_id,
    leads.first_contact_date,
    leads.landing_page_id,
    leads.acquisition_origin,
    deals.seller_id,
    deals.sdr_id,
    deals.sales_representative_id,
    deals.won_at,
    deals.business_segment,
    deals.lead_type,
    deals.business_type,
    deals.mql_id is not null as is_observed_converted,
    timestamp_diff(deals.won_at, timestamp(leads.first_contact_date), hour) / 24.0
        as days_to_close,
    deals.won_at < timestamp(leads.first_contact_date) as has_negative_close_interval,
    outcomes.first_eligible_order_at,
    outcomes.is_observed_activated,
    outcomes.days_to_first_order,
    outcomes.is_mature_30d,
    outcomes.is_mature_60d,
    outcomes.is_mature_90d,
    outcomes.is_activated_30d,
    outcomes.is_activated_60d,
    outcomes.is_activated_90d,
    outcomes.item_gmv_30d,
    outcomes.item_gmv_60d,
    outcomes.item_gmv_90d,
    outcomes.observed_item_gmv,
    outcomes.observed_freight_value
from {{ ref('stg_marketing_qualified_leads') }} as leads
left join {{ ref('stg_closed_deals') }} as deals using (mql_id)
left join {{ ref('int_seller_outcomes') }} as outcomes using (mql_id, seller_id)
