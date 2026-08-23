SELECT
    "order",
    "product",
    "quantity",
    "price",
    "id",
    "created_at",
    "modified_at"
FROM {{ source('raw', 'orderitem') }}