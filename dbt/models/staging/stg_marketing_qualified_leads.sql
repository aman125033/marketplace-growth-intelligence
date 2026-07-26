select
    cast(mql_id as string) as mql_id,
    cast(first_contact_date as date) as first_contact_date,
    cast(landing_page_id as string) as landing_page_id,
    coalesce(nullif(lower(trim(cast(origin as string))), ''), 'unknown') as acquisition_origin
from {{ source('olist_raw', 'marketing_qualified_leads') }}
