SELECT
    "customer",
    encode(digest(COALESCE("street"::text, '')::bytea, 'sha256'), 'hex') AS "street",
    encode(digest(COALESCE("number"::text, '')::bytea, 'sha256'), 'hex') AS "number",
    encode(digest(COALESCE("city"::text, '')::bytea, 'sha256'), 'hex') AS "city",
    "postal_code",
    "country",
    "id",
    "created_at",
    "modified_at"
FROM {{ source('raw', 'customeraddress') }}