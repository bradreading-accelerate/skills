---
name: msm-query
description: >
  Read and inspect Microsoft Sustainability Manager (MSM) Dataverse tables — query
  records, count data, filter by period or facility, resolve lookup GUIDs to names,
  and inspect calculation results. READ-ONLY. Use whenever the user wants to check
  what's in MSM, verify data after an import, debug missing records or unresolved
  lookups, or compare data across related tables.
---

# MSM Table Reader & Inspector

Query MSM Dataverse tables to check records, inspect data, verify schema, and debug issues without writing any data.

## When to Use

- Checking what records exist in a table
- Verifying data after an import
- Counting records with filters
- Inspecting specific records by name or ID
- Checking if lookup references resolved correctly
- Debugging calculation results (emissions table)
- Comparing data across related tables
- Quick ad-hoc queries against any MSM entity

## How It Works

This skill generates and runs READ-ONLY Python scripts against the Dataverse REST API. It never writes, updates, or deletes data.

## Inputs to Gather

Ask the user what they want to inspect. Common requests:

1. **"How many records in [table]?"** — Record count with optional filter
2. **"Show me records for [facility/period]"** — Filtered query with formatted output
3. **"What fields does [entity] have?"** — Schema inspection (see [`dataverse-entity-discovery`](../dataverse-entity-discovery/SKILL.md) for full discovery)
4. **"Check if [record] exists"** — Existence check by name or correlation ID
5. **"Show emissions for [period]"** — Emissions output inspection
6. **"What option set values for [field]?"** — Picklist values
7. **"Compare [table A] vs [table B] counts"** — Cross-table comparison

## Query Patterns

### Record Count

```python
# Simple count
url = f"{BASE}/{entity_set}/$count"
resp = session.get(url, timeout=30)
count = int(resp.text)

# Count with filter
url = f"{BASE}/{entity_set}?$count=true&$top=0&$filter=..."
resp = session.get(url, timeout=30)
count = resp.json().get('@odata.count', 0)
```

### Filtered Query with Pagination

```python
def query_all(entity_set, select, filter_expr=None, orderby=None, top=5000):
    """Query all records with pagination."""
    url = f"{BASE}/{entity_set}?$select={select}&$top={top}"
    if filter_expr:
        url += f"&$filter={filter_expr}"
    if orderby:
        url += f"&$orderby={orderby}"

    all_records = []
    while url:
        resp = session.get(url, headers=headers, timeout=60)
        if resp.status_code != 200:
            log(f"  ERROR {resp.status_code}: {resp.text[:300]}")
            break
        data = resp.json()
        all_records.extend(data.get('value', []))
        url = data.get('@odata.nextLink')
    return all_records
```

### Common Entity Queries

#### Activity Data Tables

```python
# Purchased Energy
records = query_all(
    "msdyn_purchasedenergies",
    "msdyn_name,msdyn_quantity,msdyn_transactiondate,msdyn_consumptionstartdate,"
    "msdyn_consumptionenddate,msdyn_energytype,msdyn_isrenewable,"
    "_msdyn_facilityid_value,_msdyn_quantityunit_value,"
    "_msdyn_contractualinstrumenttypeid_value,msdyn_origincorrelationid,"
    "msdyn_dataqualitytype",
    filter_expr="msdyn_consumptionstartdate ge 2024-07-01"
)

# Fugitive Emissions
records = query_all(
    "msdyn_fugitiveemissions",
    "msdyn_name,msdyn_quantity,msdyn_transactiondate,"
    "_msdyn_facilityid_value,_msdyn_greenhousegas_value,"
    "msdyn_origincorrelationid,msdyn_dataqualitytype",
    filter_expr="msdyn_consumptionstartdate ge 2024-07-01"
)

# Waste Generated in Operations
records = query_all(
    "msdyn_wastegeneratedinoperationses",
    "msdyn_name,msdyn_quantity,msdyn_transactiondate,"
    "_msdyn_facilityid_value,_msdyn_wastetypeid_value,"
    "_msdyn_materialid_value,msdyn_origincorrelationid",
    filter_expr="msdyn_consumptionstartdate ge 2024-07-01"
)
```

#### Emissions (Calculated Output)

```python
records = query_all(
    "msdyn_emissions",
    "msdyn_name,msdyn_co2e,msdyn_co2,msdyn_ch4,msdyn_n2o,"
    "msdyn_activityname,msdyn_transactiondate,msdyn_isbiogenic,"
    "_msdyn_facilityid_value,msdyn_scope",
    filter_expr="msdyn_transactiondate ge 2024-07-01T00:00:00Z and msdyn_transactiondate lt 2025-07-01T00:00:00Z",
    orderby="msdyn_transactiondate"
)
```

#### Reference Data

```python
# Facilities
facilities = query_all(
    "msdyn_facilities",
    "msdyn_facilityid,msdyn_name,msdyn_addresscity,msdyn_addressstate",
    filter_expr="statecode eq 0"
)

# Org Units
org_units = query_all(
    # Get entity set name from metadata first!
    entity_set_name,
    "msdyn_sustainabilityorganizationalunitid,msdyn_name,msdyn_organizationalunittype",
    filter_expr="statecode eq 0"
)

# Calculation Profiles
profiles = query_all(
    "msdyn_calculationprofiles",
    "msdyn_calculationprofileid,msdyn_name,statecode,msdyn_activitydatafilter",
    filter_expr="statecode eq 0"
)

# Calculation Jobs (recent)
jobs = query_all(
    "msdyn_calculationjobs",
    "msdyn_calculationjobid,msdyn_name,msdyn_status,msdyn_errormessage,"
    "msdyn_successfulactivities,msdyn_failedactivities,createdon",
    orderby="createdon desc",
    top=20
)

# Emission Factors
factors = query_all(
    "msdyn_emissionfactors",
    "msdyn_name,msdyn_co2efactor,msdyn_co2factor,msdyn_ch4factor,msdyn_n2ofactor,"
    "_msdyn_calculationlibrary_value",
    filter_expr="statecode eq 0"
)
```

#### Custom Tables

Client solutions usually add custom tables under a custom solution prefix (e.g., `xxx_`). Query them the same way:

```python
# Carbon Offsets (example)
offsets = query_all(
    "xxx_carbonoffsets",
    "xxx_name,xxx_quantity,xxx_transactiondate,"
    "_xxx_facility_value,xxx_projectname",
)

# Accrual Config (example)
configs = query_all(
    "xxx_accrualconfigurations",
    "xxx_name,xxx_category,xxx_method,xxx_active",
    filter_expr="xxx_active eq true"
)
```

### Resolving Lookup GUIDs

When query results show `_msdyn_facilityid_value` as a GUID, resolve it:

```python
# Resolve facility GUID to name
facility_guid = record['_msdyn_facilityid_value']
fac = session.get(
    f"{BASE}/msdyn_facilities({facility_guid})?$select=msdyn_name",
    headers=headers
).json()
facility_name = fac.get('msdyn_name', 'Unknown')
```

For bulk resolution, build a reverse map:
```python
facilities = query_all("msdyn_facilities", "msdyn_facilityid,msdyn_name")
guid_to_name = {f['msdyn_facilityid']: f['msdyn_name'] for f in facilities}
```

### Schema Inspection

```python
url = (
    f"{BASE}/EntityDefinitions(LogicalName='{entity_name}')/Attributes"
    "?$select=LogicalName,AttributeType,RequiredLevel,MaxLength,DisplayName"
    "&$filter=IsValidForCreate eq true or IsValidForUpdate eq true"
    "&$orderby=LogicalName"
)
```

### Option Set Values

```python
url = (
    f"{BASE}/EntityDefinitions(LogicalName='{entity_name}')"
    f"/Attributes(LogicalName='{field_name}')"
    "/Microsoft.Dynamics.CRM.PicklistAttributeMetadata"
    "?$expand=OptionSet($select=Options)"
)
```

## Output Formatting

Present results as clean tables:

```python
log(f"  {'Name':<50} {'Qty':>12} {'Date':<12} {'Facility':<30}")
log(f"  {'-'*50} {'-'*12} {'-'*12} {'-'*30}")

for r in records:
    name = r.get('msdyn_name', '')[:50]
    qty = r.get('msdyn_quantity', 0) or 0
    date = (r.get('msdyn_transactiondate') or '')[:10]
    fac = guid_to_name.get(r.get('_msdyn_facilityid_value'), 'Unknown')[:30]
    log(f"  {name:<50} {qty:>12.2f} {date:<12} {fac:<30}")

log(f"\n  Total records: {len(records)}")
log(f"  Total quantity: {sum(r.get('msdyn_quantity', 0) or 0 for r in records):,.2f}")
```

## Common Inspection Scenarios

- "How many fugitive emission records do we have?" — `msdyn_fugitiveemissions/$count`
- "Show all purchased energy for {facility}" — Filter by facility GUID, format as table
- "What emissions were generated for {month}?" — Date filter on `msdyn_emissions`, group by activity type, sum CO2e
- "What calculation jobs ran today?" — `msdyn_calculationjobs` ordered by `createdon desc`
- "Which facilities have no org unit assigned?" — Activity records where `_msdyn_organizationalunitid_value eq null`
- "Show all emission factors in our {category} library" — `msdyn_emissionfactors` filtered by library GUID

## Safety

This skill is READ-ONLY. It should:
- Only use GET requests
- Never POST, PATCH, PUT, or DELETE
- Not modify any records
- Be safe to run at any time
