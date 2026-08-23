SELECT
    "customer",
    "provider",
    encode(digest(COALESCE("account_no"::text, '')::bytea, 'sha256'), 'hex') AS "account_no",
    "id",
    "created_at",
    "modified_at"
FROM {{ source('raw', 'customerpaymentprovider') }}