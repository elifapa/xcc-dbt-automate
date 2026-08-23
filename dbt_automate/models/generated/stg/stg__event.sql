SELECT
    "type",
    "event",
    "id",
    "created_at",
    "modified_at"
FROM {{ source('raw', 'event') }}