SELECT 
    {{governed_select('source_name', 'table_name')}}
FROM {{ ref('stg__table_pii') }}