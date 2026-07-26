with eligible_seller_orders as (
    select
        items.seller_id,
        orders.order_id,
        orders.purchased_at,
        sum(items.item_gmv) as order_item_gmv,
        sum(items.freight_value) as order_freight_value
    from {{ ref('stg_order_items') }} as items
    inner join {{ ref('stg_orders') }} as orders using (order_id)
    where
        orders.is_activation_eligible
        and orders.is_within_reliable_window
    group by 1, 2, 3
),

seller_horizon_outcomes as (
    select
        deals.mql_id,
        deals.seller_id,
        deals.won_at,
        min(orders.purchased_at) as first_eligible_order_at,
        count(distinct orders.order_id) as observed_order_count,
        coalesce(sum(orders.order_item_gmv), 0) as observed_item_gmv,
        coalesce(sum(orders.order_freight_value), 0) as observed_freight_value,
        coalesce(sum(
            if(
                orders.purchased_at <= timestamp_add(deals.won_at, interval 30 day),
                orders.order_item_gmv,
                0
            )
        ), 0) as item_gmv_30d,
        coalesce(sum(
            if(
                orders.purchased_at <= timestamp_add(deals.won_at, interval 60 day),
                orders.order_item_gmv,
                0
            )
        ), 0) as item_gmv_60d,
        coalesce(sum(
            if(
                orders.purchased_at <= timestamp_add(deals.won_at, interval 90 day),
                orders.order_item_gmv,
                0
            )
        ), 0) as item_gmv_90d
    from {{ ref('stg_closed_deals') }} as deals
    left join eligible_seller_orders as orders
        on deals.seller_id = orders.seller_id
        and orders.purchased_at >= deals.won_at
    group by 1, 2, 3
)

select
    *,
    first_eligible_order_at is not null as is_observed_activated,
    timestamp_diff(first_eligible_order_at, won_at, hour) / 24.0
        as days_to_first_order,
    date_add(date(won_at), interval 30 day)
        <= date('{{ var("reliable_commerce_cutoff") }}') as is_mature_30d,
    date_add(date(won_at), interval 60 day)
        <= date('{{ var("reliable_commerce_cutoff") }}') as is_mature_60d,
    date_add(date(won_at), interval 90 day)
        <= date('{{ var("reliable_commerce_cutoff") }}') as is_mature_90d,
    first_eligible_order_at <= timestamp_add(won_at, interval 30 day)
        as is_activated_30d,
    first_eligible_order_at <= timestamp_add(won_at, interval 60 day)
        as is_activated_60d,
    first_eligible_order_at <= timestamp_add(won_at, interval 90 day)
        as is_activated_90d
from seller_horizon_outcomes
