select
    cast(mql_id as string) as mql_id,
    cast(seller_id as string) as seller_id,
    cast(sdr_id as string) as sdr_id,
    cast(sr_id as string) as sales_representative_id,
    cast(won_date as timestamp) as won_at,
    coalesce(nullif(lower(trim(cast(business_segment as string))), ''), 'unknown') as business_segment,
    coalesce(nullif(lower(trim(cast(lead_type as string))), ''), 'unknown') as lead_type,
    coalesce(nullif(lower(trim(cast(lead_behaviour_profile as string))), ''), 'unknown') as lead_behaviour_profile,
    coalesce(nullif(lower(trim(cast(business_type as string))), ''), 'unknown') as business_type,
    safe_cast(has_company as boolean) as has_company,
    safe_cast(has_gtin as boolean) as has_gtin,
    safe_cast(average_stock as numeric) as average_stock,
    safe_cast(declared_product_catalog_size as numeric) as declared_product_catalog_size,
    safe_cast(declared_monthly_revenue as numeric) as declared_monthly_revenue
from {{ source('olist_raw', 'closed_deals') }}
