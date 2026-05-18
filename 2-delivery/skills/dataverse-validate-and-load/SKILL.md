---
name: dataverse-validate-and-load
description: >
  Validate a CSV/Excel file against a Dataverse entity's schema (lookups, option sets,
  required fields, duplicates, numeric/boolean types) and optionally proceed to import
  records with lookup resolution. Use before any data load into Dataverse to catch
  referential or type errors before they commit.
---

# Dataverse Pre-Import Validation & Load

Validate source data against a Dataverse entity's schema (lookups, option sets, required fields, duplicates) and optionally proceed to load.

## When to Use

- Before importing any data file into Dataverse
- When you have a CSV or Excel export from a data warehouse, Fabric Gold layer, or external source
- To check referential integrity before committing records

## Inputs to Gather

Ask the user:

1. **Source file** — Path to CSV or Excel file
2. **Target entity** — Which Dataverse entity? (e.g., `msdyn_purchasedenergy`, `msdyn_fugitiveemission`, `{custom_prefix}_carbonoffsetallocation`)
3. **Field mapping** — Which CSV columns map to which Dataverse fields? (or auto-detect from column names)
4. **Load after validation?** — Validate only, or validate then load?

## Validation Checks

Run these checks in order:

### 1. Required Fields
Check that all required columns have non-empty values in every row.

### 2. Uniqueness
Check that the primary name/key column has no duplicates within the source file.

### 3. Lookup Resolution
For each lookup field, query Dataverse to build a valid values set, then check every source value exists:

| Common Lookups (MSM) | Entity | Match Field | Collection |
|----------------------|--------|-------------|------------|
| Facility | `msdyn_facility` | `msdyn_name` (or a property code custom field) | `msdyn_facilities` |
| Org Unit | `msdyn_sustainabilityorganizationalunit` | `msdyn_name` | via metadata |
| Unit | `msdyn_unit` | `msdyn_name` | `msdyn_units` |
| CIT | `msdyn_contractualinstrumenttype` | `msdyn_name` | via metadata |
| Greenhouse Gas | `msdyn_greenhousegas` | `msdyn_name` | via metadata |
| Material | `msdyn_material` | `msdyn_name` | `msdyn_materials` |

### 4. Option Set Validation
For picklist fields, query the metadata API to get valid values, then check source values match:

```python
url = (
    f"{BASE}/EntityDefinitions(LogicalName='{entity}')"
    f"/Attributes(LogicalName='{field}')"
    "/Microsoft.Dynamics.CRM.PicklistAttributeMetadata"
    "?$expand=OptionSet($select=Options)"
)
```

### 5. Numeric Validation
Check that quantity, cost, and other numeric fields contain valid numbers.

### 6. Boolean Validation
Check that boolean fields contain Yes/No/True/False/1/0.

### 7. Duplicate Detection
Query Dataverse for existing records matching the primary name or `msdyn_origincorrelationid` to detect duplicates.

## Validation Report Format

```
======================================================================
  VALIDATION REPORT
======================================================================
  Profile:     [entity name]
  Source:      [file path]
  Total rows:  [count]
  Valid:       [count]
  Invalid:     [count]
  Errors:      [count]
  Warnings:    [count]

  Field                              Pass   Fail   Warn  Status
  ---------------------------------- ------ ------ ------  ------
  Name                                 500      0      0   OK
  Facility                             498      2      0   !!
  Quantity                             500      0      0   OK
  ...

  ERRORS (showing first 30):
  Row    Field                          Type                 Message
  -----  ------------------------------ -------------------- --------
      5  Facility                       LOOKUP_NOT_FOUND     'XYZ' not found...
    123  Quantity                       NOT_NUMERIC          Expected numeric...

======================================================================
  RESULT: 2 of 500 ROWS FAILED
  Fix the errors above before loading.
======================================================================
```

## Load Phase

If validation passes and user confirms, proceed with loading:

1. Build lookup GUID maps for all reference fields
2. Construct Dataverse payloads with `@odata.bind` syntax
3. POST records with progress logging (every 50 records)
4. Capture errors (show first 10)
5. Print summary: success/failed counts, elapsed time

See [`dataverse-script-scaffold`](../dataverse-script-scaffold/SKILL.md) for the upload helper pattern.

### Standard Record Payload Pattern

```python
record = {
    "msdyn_name": name_value,
    "msdyn_quantity": quantity_value,
    "msdyn_transactiondate": date_value,
    "msdyn_consumptionstartdate": start_date,
    "msdyn_consumptionenddate": end_date,
    "msdyn_origincorrelationid": origin_id,
    "msdyn_facilityid@odata.bind": f"/msdyn_facilities({facility_guid})",
    "msdyn_quantityunit@odata.bind": f"/msdyn_units({unit_guid})",
    "msdyn_organizationalunitid@odata.bind": f"/msdyn_sustainabilityorganizationalunits({org_guid})",
}
```

## Validation Profile Structure

For reusable validation profiles, define a structured profile with fields, sources, targets, validations, and optional lookup metadata:

```python
PROFILES = {
    "purchased_energy_rec": {
        "entity": "msdyn_purchasedenergy",
        "fields": [
            {"source": "Name", "target": "msdyn_name", "validations": ["required", "unique"]},
            {"source": "Facility", "target": "msdyn_facilityid", "validations": ["lookup"],
             "lookup_entity": "msdyn_facility", "lookup_field": "msdyn_name", "lookup_collection": "msdyn_facilities"},
            {"source": "Quantity", "target": "msdyn_quantity", "validations": ["numeric", "required"]},
            ...
        ],
    },
}
```

New profiles should follow the same structure.
