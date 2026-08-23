SELECT
    "customer",
    "provider",
    "account_no",
    "id",
    "created_at",
    "modified_at"
FROM {{ source('raw', 'customerpaymentprovider') }}