---
name: data-reconciliation
description: >
  Compare source data (CSV, Excel, or Gold-view output) against records in a target
  system (Dataverse) to verify a load was complete and correct. Runs counts, missing-
  record detection, quantity totals, lookup-resolution checks, and optionally
  emissions/output verification. Use after any data import to verify completeness, or
  for periodic data quality checks.
---

# Data Reconciliation Report

Compare source data against what actually landed in the target system to verify an import was complete and correct.

## When to Use

- After any data import to verify all records were created
- After running calculation jobs to verify emissions were generated
- Periodic data quality checks
- Debugging missing or incorrect records

## Inputs to Gather

Ask the user:

1. **Activity type / Entity** — What was imported? (e.g., fugitive emissions, purchased energy, waste, offsets)
2. **Source file** — Path to the CSV/Excel that was used for import (or expected counts)
3. **Period** — Financial year or date range to check (e.g., FY2024-25, Jul 2025)
4. **Facility filter** — Specific facilities or all?
5. **Check calculations too?** — Should we also verify downstream calculated output (e.g., emissions)?

## Reconciliation Script

Generate a Python script using the [`dataverse-script-scaffold`](../dataverse-script-scaffold/SKILL.md) boilerplate, then implement these checks:

### Check 1: Record Count Comparison

```python
# Count source records
source_count = len(source_rows)

# Count Dataverse records
url = f"{BASE}/{entity_set}/$count"
# Or with filter:
url = f"{BASE}/{entity_set}?$filter=msdyn_consumptionstartdate ge 2024-07-01&$count=true&$top=0"
```

Output:
```
  Source records:    532
  Dataverse records: 530
  Difference:        -2 (MISMATCH)
```

### Check 2: Missing Records

Match on `msdyn_origincorrelationid` or `msdyn_name`:

```python
dv_records = api_get(
    f"{BASE}/{entity_set}"
    "?$select=msdyn_origincorrelationid,msdyn_name,msdyn_quantity"
    "&$filter=..."
    "&$top=5000"
)
dv_ids = {r['msdyn_origincorrelationid'] for r in dv_records if r.get('msdyn_origincorrelationid')}

source_ids = {row['Origin correlation ID'] for row in source_rows}

missing = source_ids - dv_ids
extra = dv_ids - source_ids
```

Output:
```
  Missing from Dataverse (in source but not loaded):
    - {location_ref}_{type}_2024-07
    - {location_ref}_{type}_2024-08

  Extra in Dataverse (loaded but not in source):
    (none)
```

### Check 3: Quantity Totals

Compare aggregated quantities between source and Dataverse:

```python
source_totals = {}
for row in source_rows:
    fac = row['Facility']
    qty = float(row['Quantity'])
    source_totals[fac] = source_totals.get(fac, 0) + qty

dv_totals = {}
for r in dv_records:
    fac = r.get('_msdyn_facilityid_value', 'Unknown')
    qty = r.get('msdyn_quantity', 0) or 0
    dv_totals[fac] = dv_totals.get(fac, 0) + qty
```

Output:
```
  Facility                  Source Qty    DV Qty       Diff    Status
  ------------------------  ----------   ----------   ------   ------
  {Facility A}                125.40       125.40      0.00   OK
  {Facility B}                  0.50         0.50      0.00   OK
  ...
```

### Check 4: Lookup Resolution

Verify that all lookup fields were resolved (not null in Dataverse):

```python
null_facility = [r for r in dv_records if not r.get('_msdyn_facilityid_value')]
null_org_unit = [r for r in dv_records if not r.get('_msdyn_organizationalunitid_value')]
null_unit = [r for r in dv_records if not r.get('_msdyn_quantityunit_value')]
```

### Check 5: Emissions Verification (if calculations expected)

```python
emissions = api_get(
    f"{BASE}/msdyn_emissions"
    "?$filter=msdyn_transactiondate ge 2024-07-01T00:00:00Z"
    " and msdyn_transactiondate lt 2025-07-01T00:00:00Z"
    " and msdyn_activityname eq '[activity type]'"
    "&$select=msdyn_co2e,msdyn_co2,msdyn_ch4,msdyn_n2o,_msdyn_facilityid_value"
    "&$top=5000"
)

activity_count = len(dv_records)
emission_count = len(emissions)
```

Output:
```
  Activity records:  532
  Emission records:  22 (non-zero qty records with matching emissions)
  Missing emissions: 0

  Total CO2e: 1,234.56 tCO2e
```

## Report Format

```
======================================================================
  DATA RECONCILIATION REPORT
======================================================================
  Entity:        msdyn_fugitiveemission
  Period:        FY2024-25 (Jul 2024 - Jun 2025)
  Source:        import-fugitive-emissions.py (532 records)
  Run date:      [timestamp]

----------------------------------------------------------------------
  CHECK 1: RECORD COUNTS                                    [PASS/FAIL]
----------------------------------------------------------------------
  Source:     532
  Dataverse:  532
  Status:     MATCH

----------------------------------------------------------------------
  CHECK 2: MISSING RECORDS                                  [PASS/FAIL]
----------------------------------------------------------------------
  Missing from Dataverse: 0
  Extra in Dataverse: 0

----------------------------------------------------------------------
  CHECK 3: QUANTITY TOTALS                                  [PASS/FAIL]
----------------------------------------------------------------------
  [Per-facility comparison table]

----------------------------------------------------------------------
  CHECK 4: LOOKUP RESOLUTION                                [PASS/FAIL]
----------------------------------------------------------------------
  Null facilities:    0
  Null org units:     0
  Null units:         0

----------------------------------------------------------------------
  CHECK 5: EMISSIONS                                        [PASS/FAIL]
----------------------------------------------------------------------
  [Emissions summary]

======================================================================
  OVERALL: [X/5 checks passed]
======================================================================
```
