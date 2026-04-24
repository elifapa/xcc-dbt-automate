{% macro governed_select(source_name, table_name) %}

  {%- set source_node = none -%}

  {% if execute %}
    {%- set source_key = 'source.'
        ~ project_name ~ '.'
        ~ source_name ~ '.'
        ~ table_name -%}

    {{ log("Looking up source: " ~ source_key, info=True) }}

    {%- set source_node = graph.sources.get(source_key) -%}

    {%- if not source_node -%}
      {{ exceptions.raise_compiler_error(
          "Source '" ~ source_name ~ "." ~ table_name ~ "' not found. Check sources.yml."
      ) }}
    {%- endif -%}

    {%- set hash_func = var('pii_hash_func', 'md5') -%}

    {#- Build SELECT expressions -#}
    {%- set select_cols = [] -%}
    {%- for col_name, col in source_node.columns.items() -%}
      {%- if col.meta.get('pii', false) -%}
        {%- set method = col.meta.get('anonymization_methods', []) -%}
        {%- if method is string -%}
          {%- set method = [method] -%}
        {%- endif -%}

        {%- if 'hash' in method or method == [] -%}
          {%- do select_cols.append(
              "encode(digest(COALESCE(" ~ col_name ~ "::text, ''), '" ~ hash_func ~ "'), 'hex') AS " ~ col_name
          ) -%}
        {%- elif 'email' in method -%}
          {%- do select_cols.append(anonymize_email(col_name)) -%}

        {%- elif 'address_state' in method -%}
          {%- do select_cols.append(extract_state(col_name)) -%}

        {%- elif 'phone' in method -%}
          {%- do select_cols.append(anonymize_phone(col_name)) -%}

        {%- elif 'anonymize_last_name' in method -%}
          {%- do select_cols.append(anonymize_last_name(col_name)) -%}

        {%- else -%}
          {%- if 'date_bucket' in method -%}
            {%- do select_cols.append(bucket_birth_year(col_name)) -%}
          {%- endif -%}

          {%- if 'date_extract_year' in method -%}
            {%- do select_cols.append(extract_year(col_name)) -%}
          {%- endif -%}

          {%- if 'date_extract_month' in method -%}
            {%- do select_cols.append(extract_month(col_name)) -%}
          {%- endif -%}
        {%- endif -%}

      {%- else -%}
        {%- do select_cols.append(col_name) -%}
      {%- endif -%}
    {%- endfor -%}

    {{ select_cols | join(',\n  ') }}

  {% endif %}

{% endmacro %}

------------------------------------
-- DATE
------------------------------------
{%macro bucket_birth_year(date_col) %}
  CASE
    WHEN EXTRACT(YEAR FROM {{ date_col }}) < 1920 THEN '1900-1919'
    WHEN EXTRACT(YEAR FROM {{ date_col }}) < 1940 THEN '1920-1939'
    WHEN EXTRACT(YEAR FROM {{ date_col }}) < 1960 THEN '1940-1959'
    WHEN EXTRACT(YEAR FROM {{ date_col }}) < 1980 THEN '1960-1979'
    WHEN EXTRACT(YEAR FROM {{ date_col }}) < 2000 THEN '1980-1999'
    WHEN EXTRACT(YEAR FROM {{ date_col }}) < 2020 THEN '2000-2019'
    WHEN EXTRACT(YEAR FROM {{ date_col }}) < 2020 THEN '2000-2019'
    ELSE '2020+'
  END AS {{ date_col }}_bucket
{% endmacro %}

{%macro extract_year(date_col) %}
  EXTRACT(YEAR FROM {{ date_col }}) AS {{ date_col }}_year
{% endmacro %}

{%macro extract_month(date_col) %}
  EXTRACT(MONTH FROM {{ date_col }}) AS {{ date_col }}_month
{% endmacro %}

------------------------------------
-- EMAIL
------------------------------------
{%macro anonymize_email(email_col) %}
  CONCAT(
    LEFT(SUBSTRING({{ email_col }}, 1, POSITION('@' IN {{ email_col }}) - 1), 1),
    '***@',
    SUBSTRING({{ email_col }}, POSITION('@' IN {{ email_col }}) + 1)
  ) AS {{ email_col }}
{% endmacro %}

------------------------------------
-- PHONE 
------------------------------------
{%macro anonymize_phone(phone_col) %}
  CONCAT('XXX-XXX-', RIGHT({{ phone_col }}, 4)) AS {{ phone_col }}
{% endmacro %}

------------------------------------
-- ADDRESS
------------------------------------
{% macro extract_state(address_col) %}
  split_part(trim(split_part({{ address_col }}, ',', -1)), ' ', 1) AS {{ address_col }}_state
{% endmacro %}

{% macro extract_postal_code(address_col) %}
  split_part(trim(split_part({{ address_col }}, ',', -1)), ' ', -1) AS {{ address_col }}_postal_code
{% endmacro %}

------------------------------------
-- NAME 
------------------------------------
{%macro anonymize_last_name(name_col) %}
  CONCAT(split_part({{ name_col }}, ' ', 1),
         ' ',
         left(split_part({{ name_col }}, ' ', -1), 1),
         '.') AS {{ name_col }}
{% endmacro %}

