---
name: msm-calc-setup
description: >
  Create a complete Microsoft Sustainability Manager (MSM) calculation chain — factor
  library, emission factors, calculation model, calculation profile, and factor
  mappings — for a new activity type or emission scope. Use whenever a new scope,
  activity type, financial year, or factor library needs to be configured in MSM.
---

# MSM Calculation Model + Profile Setup

Generate a Python script that creates the full Microsoft Sustainability Manager (MSM) calculation infrastructure for a new activity type or emission scope.

## When to Use

- Setting up calculations for a new activity type (e.g., business travel, natural gas, diesel)
- Adding a new financial year's calculation profile
- Creating custom factor libraries for client-specific emission factors

## Inputs to Gather

Ask the user:

1. **Scope** — Which GHG scope? (1, 2, 3)
2. **Activity type** — Emission source entity (e.g., `msdyn_stationarycombustion`, `msdyn_purchasedenergy`)
3. **Factor source** — NGA / NGER / EPA / DEFRA / custom client factors etc.
4. **Factor library name** — e.g., "{Client} - Waste Factor Library"
5. **Model name** — e.g., "{Client} - Waste Scope 3 Cat 5"
6. **Profile name** — e.g., "{Client} - Waste FY2024-25"
7. **Factors** — List of emission factors with names, values, and units
8. **Factor mapping dimension** — What maps to what? (Material, Fuel Type, Vehicle Type, etc.)
9. **Profile filter** — Activity data filter (e.g., `msdyn_wastequantityunit = metricton`, date range)

## Calculation Chain Structure

The MSM calculation engine works as a chain. Every link must exist:

```
Factor Library
  └── Emission Factors (1:N)
        └── Factor Mappings (link factor to reference data)
              └── Calculation Model (flow JSON defining calc steps)
                    └── Calculation Profile (filter + period + model association)
```

## Script Structure

Generate a script following the [`dataverse-script-scaffold`](../dataverse-script-scaffold/SKILL.md) boilerplate, then add these domain-specific steps:

### Step 1: Resolve Reference IDs

```python
ENTITIES = [
    'msdyn_calculationlibrary',           # Factor libraries
    'msdyn_emissionfactor',               # Emission factors
    'msdyn_emissionlookup',               # Factor mappings (entity is emissionlookup, not factormapping)
    'msdyn_emissioncalculation',          # Calculation models (entity set: msdyn_emissioncalculations)
    'msdyn_calculationprofile',           # Calculation profiles
    'msdyn_emissionsource',               # Emission sources (e.g., "Fugitive emissions")
    'msdyn_sustainabilitydatadefinition', # Data definitions
    'msdyn_material',                     # Materials (for waste)
    'msdyn_fueltype',                     # Fuel types (for combustion)
]

libraries = api_get(f"{BASE}/{es('msdyn_calculationlibrary')}?$filter=msdyn_name eq '{LIBRARY_NAME}'&$select=msdyn_calculationlibraryid,msdyn_name")
sources = api_get(f"{BASE}/{es('msdyn_emissionsource')}?$filter=msdyn_name eq '{SOURCE_NAME}'&$select=msdyn_emissionsourceid,msdyn_name")
datadefs = api_get(f"{BASE}/{es('msdyn_sustainabilitydatadefinition')}?$filter=msdyn_name eq '{DATADEF_NAME}'&$select=msdyn_sustainabilitydatadefinitionid,msdyn_name")
```

### Step 2: Create Factor Library (if not exists)

```python
library_payload = {
    "msdyn_name": LIBRARY_NAME,
    "msdyn_description": "...",
    "msdyn_librarytype": 700610001,  # Custom
}
```

### Step 3: Create Emission Factors

```python
factor_payload = {
    "msdyn_name": factor_name,
    "msdyn_co2factor": co2_value,
    "msdyn_ch4factor": ch4_value,
    "msdyn_n2ofactor": n2o_value,
    "msdyn_co2efactor": co2e_value,
    "msdyn_hfcsfactor": hfcs_value,
    "msdyn_calculationlibrary@odata.bind": f"/{es('msdyn_calculationlibrary')}({library_guid})",
    "msdyn_emissionsource@odata.bind": f"/{es('msdyn_emissionsource')}({source_guid})",
}
```

### Step 4: Create Factor Mappings

Factor mappings link reference data (material, fuel type, etc.) to emission factors.

```python
# For material-based mapping (waste):
MATERIAL_NAV_PROP = "msdyn_referencedataid_msdyn_material_msdyn_material@odata.bind"

mapping_payload = {
    "msdyn_name": f"FM - {factor_name}",
    MATERIAL_NAV_PROP: f"/msdyn_materials({material_guid})",
    "msdyn_emissionfactor@odata.bind": f"/{es('msdyn_emissionfactor')}({factor_guid})",
    "msdyn_calculationlibrary@odata.bind": f"/{es('msdyn_calculationlibrary')}({library_guid})",
}
```

**Known polymorphic nav prop patterns for factor mapping `msdyn_referencedataid`:**

| Dimension | Nav Property | Entity Set |
|-----------|-------------|------------|
| Material | `msdyn_referencedataid_msdyn_material_msdyn_material@odata.bind` | `msdyn_materials` |
| Fuel Type | `msdyn_referencedataid_msdyn_fueltype_msdyn_fueltype@odata.bind` | `msdyn_fueltypes` |
| Vehicle Type | `msdyn_referencedataid_msdyn_vehicletype_msdyn_vehicletype@odata.bind` | `msdyn_vehicletypes` |

### Step 5: Create Calculation Model

```python
flow_json = json.dumps({"msdyn_material": "Activity.msdyn_materialid"})

model_payload = {
    "msdyn_name": MODEL_NAME,
    "msdyn_emissionsource@odata.bind": f"/{es('msdyn_emissionsource')}({source_guid})",
    "msdyn_calculationlibrary@odata.bind": f"/{es('msdyn_calculationlibrary')}({library_guid})",
    "msdyn_scope": scope_value,           # 700610000=Scope1, 700610001=Scope2, 700610002=Scope3
    "msdyn_calculationflow": flow_json,
    "msdyn_reportingstep": "Quantity",    # or "Report"
}
```

**Scope option set values:**
- Scope 1: `700610000`
- Scope 2: `700610001`
- Scope 3: `700610002`

### Step 6: Create Calculation Profile

```python
profile_payload = {
    "msdyn_name": PROFILE_NAME,
    "msdyn_sustainabilitydatadefinition@odata.bind": f"/{es('msdyn_sustainabilitydatadefinition')}({datadef_guid})",
    "msdyn_activitydatafilter": "$filter=msdyn_wastequantityunit eq 'metricton'",
}
```

### Step 7: Associate Profile to Model (N:N)

```python
N2N_NAV = "msdyn_msdyn_calculationprofile_msdyn_emissionca"

assoc_url = (
    f"{org_url}/api/data/v9.2/"
    f"{es('msdyn_calculationprofile')}({profile_guid})/"
    f"{N2N_NAV}/$ref"
)
assoc_payload = {
    "@odata.id": f"{org_url}/api/data/v9.2/{es('msdyn_emissioncalculationmodel')}({model_guid})"
}
resp = requests.post(assoc_url, headers=headers, json=assoc_payload)
```

### Step 8: Verify

Query back the created objects and confirm they're linked:
- Factor library exists with correct factors
- Factor mappings point to correct references
- Model has correct flow JSON and scope
- Profile is associated to model
- Profile filter matches expected activity data

## Common Flow JSON Patterns

```python
# Material-based (waste)
{"msdyn_material": "Activity.msdyn_materialid"}

# Fuel type-based (stationary combustion, natural gas)
{"msdyn_fueltype": "Activity.msdyn_fueltypeid"}

# Direct quantity x factor (fugitive emissions)
# Uses "Report" step with greenhouse gas lookup
{"msdyn_greenhousegas": "Activity.msdyn_greenhousegasid"}
```

## Quality Checklist

- [ ] Factor library created or reused
- [ ] All emission factors created with correct CO2/CH4/N2O/CO2e values
- [ ] Factor mappings link correct reference data to factors
- [ ] Model flow JSON matches the intended calculation path
- [ ] Model scope is correct (1, 2, or 3)
- [ ] Profile filter correctly scopes to intended activity data
- [ ] N:N association between profile and model established
- [ ] Verification step confirms all components are linked
