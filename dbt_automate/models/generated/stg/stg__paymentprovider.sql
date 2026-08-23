SELECT
    "name",
    "fixed_payment_costs",
    "percentage_payment_costs",
    "id",
    "created_at",
    "modified_at"
FROM {{ source('raw', 'paymentprovider') }}