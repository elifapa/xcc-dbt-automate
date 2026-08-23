SELECT
    "name",
    "email",
    "phone_number",
    "id",
    "created_at",
    "modified_at"
FROM {{ source('raw', 'customer') }}