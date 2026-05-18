---
name: msm-gold-view-builder
description: >
  Generate a Microsoft Fabric Lakehouse Gold layer SQL view that transforms a Silver
  source extract (Envizi monthly extract, supplier feed, etc.) into Microsoft
  Sustainability Manager (MSM) schema records ready for Dataverse import. Use
  whenever a new activity type, scope, or data category needs a Gold view, or when
  rebuilding an existing view with updated business logic.
---

# Gold Layer SQL View Builder (MSM target)

Generate a Fabric Lakehouse Gold layer SQL view that transforms Silver source data into MSM-aligned records.

## When to Use

- Adding a new activity type to the MSM data pipeline
- Creating a new view for a different scope or data category
- Rebuilding an existing view with updated business logic

## Inputs to Gather

Ask the user:

1. **Scope & Category** — Which GHG scope? (1, 2, 3) Which activity type? (fugitive, electricity, waste, water, business travel, etc.)
2. **Target MSM entity** — e.g., `msdyn_purchasedenergy`, `msdyn_fugitiveemission`, `msdyn_wastegeneratedinoperations`
3. **Source filter** — Which `Category` value (or equivalent) in the source data? (e.g., "Refrigerants and Other Gases", "Electricity", "Water")
4. **Mapping rules** — Any field transformations? (gas type mapping, unit conversion, record splitting, etc.)
5. **Facility filter** — Specific phase or all?

## File Naming Convention

```
v_activity_scope{N}_{type}_{source}.sql
```

Examples:
- `v_activity_scope1_fugitive_envizi.sql`
- `v_activity_scope2_electricity_envizi.sql`
- `v_activity_scope3_waste_envizi.sql`
- `v_activity_scope3_water_envizi.sql`
- `v_activity_scope3_tenant_electricity_envizi.sql`

## View Template

Every Gold view MUST follow this exact structure:

```sql
-- =============================================================================
-- MSM Gold View: [Activity Type] - Scope [N] - [Source]
-- =============================================================================
--
-- Transforms Silver [source] extract into MSM [EntityName]
-- records for [description of what this covers].
--
-- TARGET MSM TABLE: [Display Name] ([entity_logical_name])
--
-- MSM CONFIGURATION DEPENDENCIES:
--   1. [Reference data required - e.g., greenhouse gases, materials, CITs]
--   2. [Factor library name]
--   3. [Calculation model name and details]
--   4. [Calculation profile name and filter]
--   5. [Any other config prerequisites]
--
-- CALCULATION:
--     [Formula description]
--     [Method reference - e.g., NGER Method 3]
--     [Factor source - e.g., NGA 2024, AR5]
--
-- [DATA MAPPING TABLE if applicable - e.g., gas types, disposal methods]
--
-- FACILITY FILTER:
--   [Description of which facilities are included and why]
--
-- EXPECTED RECORD COUNTS:
--   [Breakdown of expected rows]
--
-- HISTORY:
--   [Date]  [Change description]
-- =============================================================================

CREATE OR ALTER VIEW [Gold_MSM].[v_activity_scope{N}_{type}_{source}] AS

WITH

-- ---------------------------------------------------------------------------
-- CTE 1: [Name]Raw
-- Base records with initial transformations
-- ---------------------------------------------------------------------------
[Name]Raw AS (
    SELECT
        -- Source passthrough columns
        e.[Level_2_Group],
        e.[Level_3_Group],
        e.[Country],
        e.[Region],
        e.[Location],
        e.[Location_Reference],
        e.[Data_Type],
        e.[Item_Number],
        e.[Account_Ref_Meter_Name],
        e.[Supplier],
        e.[Reader___Notes],
        e.[Occurred_On],
        e.[Actual_Data],
        e.[Estimated_Data],
        e.[Accrued_Data],
        e.[Total_Reporting_Amount],
        e.[Total_Reporting_Cost],
        e.[Cost_Unit],
        e.[Account_Style_Component],
        e.[Start_Period],
        e.[End_Period],

        -- Computed columns
        CAST(e.[Total_Reporting_Amount] AS DECIMAL(18,6)) AS Quantity,

        -- Business logic mappings (CASE statements)
        ...

    FROM [{lakehouse}].[Silver_{Source}].[{source_table}] e

    WHERE e.[Category] = '[Source Category]'
      AND e.[Item_Type] = 'Account'
      AND e.[Location_Reference] IN (...)
),

-- ---------------------------------------------------------------------------
-- CTE 2+: Additional transformation CTEs as needed
-- ---------------------------------------------------------------------------

-- ===========================================================================
-- FINAL OUTPUT
-- ===========================================================================
SELECT

    ---------------------------------------------------------------------------
    -- MSM Standard Fields: [EntityName] ([entity_logical_name])
    ---------------------------------------------------------------------------

    -- Name: naming convention
    CONCAT(...) AS [Name],

    -- [Field-by-field MSM mappings]
    ...

    -- Data quality derived from actual/estimated/accrued
    CASE
        WHEN CAST(ISNULL([Actual_Data], 0) AS DECIMAL(18,6)) <> 0
            THEN 'Actual'
        WHEN CAST(ISNULL([Estimated_Data], 0) AS DECIMAL(18,6)) <> 0
            THEN 'Estimated'
        WHEN CAST(ISNULL([Accrued_Data], 0) AS DECIMAL(18,6)) <> 0
            THEN 'Other'
        ELSE 'Actual'
    END AS [Data quality type],

    -- Organizational hierarchy
    [Level_3_Group] AS [Organizational unit],
    [Country] AS [Country/region],
    [Location] AS [Facility],

    -- Transaction date
    [Occurred_On] AS [Transaction date],

    -- Consumption period
    [Occurred_On] AS [Consumption start date],
    EOMONTH([Occurred_On]) AS [Consumption end date],

    -- Evidence
    [Account_Ref_Meter_Name] AS [Evidence],

    -- Origin correlation ID
    CONCAT(
        [Location_Reference], '_',
        [unique_type_identifier], '_',
        FORMAT(CAST([Occurred_On] AS DATE), 'yyyy-MM')
    ) AS [Origin correlation ID],

    -- Data connection
    CONCAT('[Type] - ', [Location], ' FY{NN}') AS [Data connection],

    -- Sustainability data definition
    '[data definition name]' AS [Sustainability data definition],

    ---------------------------------------------------------------------------
    -- Custom extension fields ({custom_prefix}_*)
    ---------------------------------------------------------------------------
    ...

    ---------------------------------------------------------------------------
    -- Source passthrough columns (audit - prefixed with underscore)
    ---------------------------------------------------------------------------
    [Start_Period] AS [_Start_Period],
    [End_Period] AS [_End_Period],
    [Location_Reference] AS [_Location_Reference],
    [Level_2_Group] AS [_Sector],
    [Region] AS [_Region],
    [Data_Type] AS [_DataType],
    [Account_Style_Component] AS [_AcctStyle],
    [Account_Ref_Meter_Name] AS [_MeterName],
    [Item_Number] AS [_ItemNumber]

FROM [Name]Raw;
```

## Column Ordering Rules

The final SELECT must always follow this order:
1. **MSM standard fields** — Name, Description, lookups, quantities, dates
2. **Custom extension fields** — client custom prefix (e.g., `xxx_*`)
3. **Debug/audit columns** — Prefixed with underscore `_`, NOT imported to MSM

## Key Patterns

### Data Quality Derivation
When source data has separate columns for actual/estimated/accrued values, derive `Data quality type` from whichever is non-zero. Default to 'Actual' for confirmed zero usage.

### Origin Correlation ID
Must be unique per row: `{LocationRef}_{TypeCode}_{yyyy-MM}`. This enables idempotent reloads.

### Electricity Record Splitting
Scope 2 electricity views often split each source record into up to 2 output records:
- Renewable-covered portion (Is Renewable = Yes, zero emission factor)
- Residual portion (Is Renewable = No, grid emission factor)

Use custom fields under the client's custom prefix, e.g.:
`xxx_energymarkettype`, `xxx_lgccoveragekwh`, `xxx_lgccoveragepct`, `xxx_recordtype`

### Unit Conversions
- Waste: short tons to metric tonnes (multiply by 0.907185)
- Fugitive: usually already in kg, no conversion needed
- Water: kL to kL, no conversion
- Electricity: kWh to kWh, no conversion

## Source Table

Adjust per project. Typical pattern:
```sql
[{lakehouse}].[Silver_{Source}].[{source_table_name}]
```

## Existing Views for Reference

When working on a project, read the existing views in the Gold layer to see established patterns. Look for:
- Gas type mapping CASE statements (fugitive)
- Record splitting, CIT mapping, custom fields (electricity)
- Unit conversion, disposal method mapping (waste)
- Simple category filter (water)
- Embedded network handling (tenant electricity)
