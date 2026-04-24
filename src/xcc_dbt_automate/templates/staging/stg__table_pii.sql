SELECT 
    {{governed_select('source_name', 'table_name')}}
FROM {{ source('source_name', 'table_name') }}