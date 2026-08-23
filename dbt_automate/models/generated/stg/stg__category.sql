SELECT
    "name",
    "parent",
    "id",
    "created_at",
    "modified_at"
FROM {{ source('raw', 'category') }}