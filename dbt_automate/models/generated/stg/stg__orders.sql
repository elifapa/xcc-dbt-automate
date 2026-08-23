SELECT
    "customer",
    "status",
    "customer_address",
    "id",
    "created_at",
    "modified_at"
FROM {{ source('raw', 'orders') }}