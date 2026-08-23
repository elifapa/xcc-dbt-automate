SELECT
    "name",
    "description",
    "EAN",
    "price",
    "discount_percent",
    "brand",
    "inventory",
    "published",
    "id",
    "created_at",
    "modified_at"
FROM {{ source('raw', 'product') }}