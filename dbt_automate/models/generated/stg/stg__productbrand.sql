SELECT
    "name",
    "id",
    "created_at",
    "modified_at"
FROM {{ source('raw', 'productbrand') }}