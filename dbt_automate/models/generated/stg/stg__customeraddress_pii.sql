SELECT
    "customer",
    "street",
    "number",
    "city",
    "postal_code",
    "country",
    "id",
    "created_at",
    "modified_at"
FROM {{ source('raw', 'customeraddress') }}