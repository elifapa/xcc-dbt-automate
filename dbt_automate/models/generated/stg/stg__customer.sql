SELECT
    encode(digest(COALESCE("name"::text, '')::bytea, 'sha256'), 'hex') AS "name",
    CONCAT(LEFT(SUBSTRING("email", 1, POSITION('@' IN "email") - 1), 1),'***@',SUBSTRING("email", POSITION('@' IN "email") + 1)) AS "email",
    encode(digest(COALESCE("phone_number"::text, '')::bytea, 'sha256'), 'hex') AS "phone_number",
    "id",
    "created_at",
    "modified_at"
FROM {{ source('raw', 'customer') }}