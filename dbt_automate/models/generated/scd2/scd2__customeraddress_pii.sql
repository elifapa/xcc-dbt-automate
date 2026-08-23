SELECT
    "customer",
    "street",
    "number",
    "city",
    "postal_code",
    "country",
    "id",
    "created_at",
    "modified_at",
    "modified_at" AS start_datetime,
    LEAD("modified_at") OVER (PARTITION BY "id" ORDER BY "modified_at") AS end_datetime,
    CASE WHEN LEAD("modified_at") OVER (PARTITION BY "id" ORDER BY "modified_at") IS NULL THEN TRUE ELSE FALSE END AS is_active
FROM {{ ref('stg__customeraddress_pii') }}