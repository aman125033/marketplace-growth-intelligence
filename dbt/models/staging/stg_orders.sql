select
    cast(order_id as string) as order_id,
    cast(customer_id as string) as customer_id,
    lower(trim(cast(order_status as string))) as order_status,
    cast(order_purchase_timestamp as timestamp) as purchased_at,
    cast(order_approved_at as timestamp) as approved_at,
    cast(order_delivered_carrier_date as timestamp) as delivered_to_carrier_at,
    cast(order_delivered_customer_date as timestamp) as delivered_to_customer_at,
    cast(order_estimated_delivery_date as timestamp) as estimated_delivery_at,
    lower(trim(cast(order_status as string))) in (
        'approved', 'invoiced', 'processing', 'shipped', 'delivered'
    ) as is_activation_eligible,
    date(cast(order_purchase_timestamp as timestamp))
        <= date('{{ var("reliable_commerce_cutoff") }}') as is_within_reliable_window
from {{ source('olist_raw', 'orders') }}
