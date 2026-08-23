SELECT
    "category",
    "product",
    "id",
    "created_at",
    "modified_at"
FROM {{ source('raw', 'productcategory') }}