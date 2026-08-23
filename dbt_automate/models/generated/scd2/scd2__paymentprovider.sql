SELECT
    "name",
    "fixed_payment_costs",
    "percentage_payment_costs",
    "id",
    "created_at",
    "modified_at",
    "modified_at" AS start_datetime,
    LEAD("modified_at") OVER (PARTITION BY "id" ORDER BY "modified_at") AS end_datetime,
    CASE WHEN LEAD("modified_at") OVER (PARTITION BY "id" ORDER BY "modified_at") IS NULL THEN TRUE ELSE FALSE END AS is_active
FROM {{ ref('stg__paymentprovider') }}