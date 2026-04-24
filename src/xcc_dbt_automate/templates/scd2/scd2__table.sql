SELECT 
    {{governed_select('source_name', 'table_name')}}
FROM {{ ref('table_name') }}