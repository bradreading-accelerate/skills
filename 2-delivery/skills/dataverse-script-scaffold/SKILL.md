---
name: dataverse-script-scaffold
description: >
  Scaffold a new Python script that talks to the Dataverse REST API, with standard
  device-code auth, OData helpers (GET/POST/PATCH with pagination), entity-set
  resolution from metadata, lookup map builders, and @odata.bind patterns. Use as
  the boilerplate for any new import, query, create, update, discovery, or
  validation script.
---

# New Dataverse Script Scaffold

Generate a new Python script that follows established Dataverse integration patterns.

## When to Use

- Creating any new script that talks to Dataverse REST API
- Import scripts, query scripts, discovery scripts, schema creation scripts, update scripts

## Inputs to Gather

Ask the user:

1. **Script purpose** — What does this script do? (import, query, create, update, discover, validate)
2. **Target entity** — Which Dataverse entity?
3. **Operations needed** — Read-only (GET) or read-write (GET + POST/PATCH)?
4. **Source data** — If importing: CSV, Excel, or inline data?
5. **Lookup entities** — Which reference tables need lookup maps? (facility, org unit, unit, etc.)

## Script Template

Every script SHOULD follow this structure. These patterns are battle-tested across many scripts.

### File Header

```python
"""
[Description of what the script does]

[Details about source data, target entity, filters applied]

Uses device code auth. Config loaded from config.json.

Usage:
    py script-name.py
"""
import sys, json, os, traceback, time

try:
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
except Exception:
    pass

def log(msg=""):
    print(msg, flush=True)

try:
    import requests
    from azure.identity import DeviceCodeCredential
except ImportError as e:
    log(f"Missing package: {e}")
    log("Run: pip install azure-identity requests")
    input("\nPress Enter to exit...")
    sys.exit(1)

# Microsoft public client ID for Dynamics. Safe to hardcode.
DYNAMICS_CLIENT_ID = "51f81489-12ee-4a9e-aaae-a2591f45987d"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
```

### Auth & Config Section

```python
# =====================================================================
# AUTH + CONFIG
# =====================================================================

def load_config():
    config_path = os.path.join(SCRIPT_DIR, 'config.json')
    if os.path.exists(config_path):
        with open(config_path, 'r') as f:
            return json.load(f)
    return {}

def device_code_callback(verification_uri, user_code, expires_on):
    log("")
    log("=" * 60)
    log(f"  Open this URL:  {verification_uri}")
    log(f"  Enter code:     {user_code}")
    log("=" * 60)
    log()
    log("Waiting for you to sign in via the browser...")

def authenticate(org_url, tenant_id):
    credential = DeviceCodeCredential(
        tenant_id=tenant_id,
        client_id=DYNAMICS_CLIENT_ID,
        prompt_callback=device_code_callback,
    )
    token = credential.get_token(f"{org_url}/.default")
    log("Token acquired.\n")
    return {
        'Authorization': f'Bearer {token.token}',
        'OData-MaxVersion': '4.0',
        'OData-Version': '4.0',
        'Accept': 'application/json',
        'Content-Type': 'application/json',
        'Prefer': 'return=minimal',
    }
```

### Entity Set Resolution

```python
# =====================================================================
# METADATA HELPERS
# =====================================================================

def get_entity_set_name(org_url, headers, entity_logical_name):
    url = (
        f"{org_url}/api/data/v9.2/"
        f"EntityDefinitions(LogicalName='{entity_logical_name}')"
        "?$select=EntitySetName"
    )
    resp = requests.get(url, headers=headers)
    resp.raise_for_status()
    return resp.json()['EntitySetName']

ENTITY_SETS = {}

def es(entity_logical_name):
    return ENTITY_SETS[entity_logical_name]
```

### API Helpers (for read-write scripts)

```python
# =====================================================================
# API HELPERS
# =====================================================================

def api_get(url):
    """GET with OData pagination."""
    all_records = []
    while url:
        resp = requests.get(url, headers=headers, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        all_records.extend(data.get('value', []))
        url = data.get('@odata.nextLink')
    return all_records

def api_post(endpoint, payload):
    """POST with error reporting."""
    url = f"{org_url}/api/data/v9.2/{endpoint}"
    resp = requests.post(url, headers=headers, json=payload, timeout=30)
    if resp.status_code not in (200, 201, 204):
        log(f"  POST {resp.status_code}: {resp.text[:500]}")
        return None
    return resp

def api_patch(endpoint, record_id, payload):
    """PATCH an existing record."""
    url = f"{org_url}/api/data/v9.2/{endpoint}({record_id})"
    resp = requests.patch(url, headers=headers, json=payload, timeout=30)
    if resp.status_code not in (200, 204):
        log(f"  PATCH {resp.status_code}: {resp.text[:500]}")
        return None
    return resp
```

### Lookup Map Pattern

For each reference entity needed, generate a builder function:

```python
def build_ENTITY_map(org_url, headers):
    """Query [Entity] and build name -> GUID map."""
    log("  Loading [entities]...")
    url = (
        f"{org_url}/api/data/v9.2/{es('msdyn_ENTITY')}"
        "?$select=msdyn_ENTITYid,msdyn_name"
        "&$filter=statecode eq 0"
        "&$top=5000"
    )
    all_records = []
    while url:
        resp = requests.get(url, headers=headers)
        resp.raise_for_status()
        data = resp.json()
        all_records.extend(data.get('value', []))
        url = data.get('@odata.nextLink')

    result_map = {}
    for r in all_records:
        name = r.get('msdyn_name', '')
        guid = r.get('msdyn_ENTITYid', '')
        if name and guid:
            result_map[name.lower()] = guid

    log(f"    Loaded {len(all_records)} [entities]")
    return result_map
```

### Common Lookup Entities (MSM domain)

| Entity | Entity Set | ID Field | Filter |
|--------|-----------|----------|--------|
| `msdyn_facility` | `msdyn_facilities` | `msdyn_facilityid` | none |
| `msdyn_sustainabilityorganizationalunit` | via metadata | `msdyn_sustainabilityorganizationalunitid` | none |
| `msdyn_unit` | `msdyn_units` | `msdyn_unitid` | `$filter=msdyn_name eq 'kg'` |
| `msdyn_greenhousegas` | via metadata | `msdyn_greenhousegasid` | `statecode eq 0` |
| `msdyn_contractualinstrumenttype` | via metadata | `msdyn_contractualinstrumenttypeid` | none |
| `msdyn_material` | `msdyn_materials` | `msdyn_materialid` | none |
| `msdyn_industrialprocesstype` | via metadata | `msdyn_industrialprocesstypeid` | none |

### @odata.bind Reference Pattern

```python
# Standard lookups
"msdyn_facilityid@odata.bind": f"/{es('msdyn_facility')}({facility_guid})"
"msdyn_quantityunit@odata.bind": f"/{es('msdyn_unit')}({unit_guid})"
"msdyn_organizationalunitid@odata.bind": f"/{es('msdyn_sustainabilityorganizationalunit')}({org_unit_guid})"
"msdyn_greenhousegas@odata.bind": f"/{es('msdyn_greenhousegas')}({gas_guid})"
"msdyn_contractualinstrumenttypeid@odata.bind": f"/{es('msdyn_contractualinstrumenttype')}({cit_guid})"

# Polymorphic lookup for factor mapping (material)
"msdyn_referencedataid_msdyn_material_msdyn_material@odata.bind": f"/msdyn_materials({material_guid})"
```

### Main Block Pattern

```python
# =====================================================================
# MAIN
# =====================================================================

try:
    config = load_config()
    org_url = config.get('orgUrl', '')
    tenant_id = config.get('tenantId', '')

    if org_url and tenant_id:
        log(f"Loaded from config.json:")
        log(f"  Org URL:   {org_url}")
        log(f"  Tenant ID: {tenant_id}")
    else:
        org_url = input("Enter customer org URL: ").strip().rstrip('/')
        tenant_id = input("Enter customer tenant ID: ").strip()

    log("\nAuthenticating...")
    headers = authenticate(org_url, tenant_id)

    # Step 1: Resolve entity set names
    log("=" * 60)
    log("STEP 1: Resolving entity sets...")
    log("=" * 60)
    entities_needed = ['msdyn_facility', ...]  # Add what's needed
    for ent in entities_needed:
        ENTITY_SETS[ent] = get_entity_set_name(org_url, headers, ent)
        log(f"  {ent} -> {ENTITY_SETS[ent]}")

    # Step 2: Build lookup maps
    # Step 3: Read/process data
    # Step 4: Build records / execute operations
    # Step 5: Upload / verify

except Exception as e:
    log(f"\nERROR: {e}")
    traceback.print_exc()

input("\nPress Enter to exit...")
```

### Upload Pattern (for import scripts)

```python
def upload_records(org_url, headers, entity_set, records, entity_label):
    total = len(records)
    success = 0
    failed = 0
    errors = []

    log(f"\n  Uploading {total} {entity_label} records...")

    for i, record in enumerate(records):
        resp = requests.post(
            f"{org_url}/api/data/v9.2/{entity_set}",
            headers=headers,
            json=record,
        )

        if resp.status_code in (200, 201, 204):
            success += 1
        else:
            failed += 1
            if len(errors) < 10:
                errors.append(f"    Row {i+1}: {resp.status_code} -- {resp.text[:300]}")

        if (i + 1) % 50 == 0 or (i + 1) == total:
            log(f"    Progress: {i+1}/{total} ({success} OK, {failed} failed)")

    if errors:
        log(f"\n  First {len(errors)} errors:")
        for e in errors:
            log(e)

    return success, failed
```

### Origin Correlation ID Pattern

For import scripts, always generate a unique origin correlation ID:

```python
origin_id = f"{location_ref}_{type_code}_{period_yyyy_mm}"
```

### Naming Convention

Activity data records: `{ClientCode}-{Location}-{AccountRef}` or `{location}_{date}_{type}`

## File Naming

Scripts should be named: `{verb}-{entity-or-domain}.py`

Examples:
- `import-fugitive-emissions.py`
- `create-waste-calc-model-profile.py`
- `query-calc-models.py`
- `discover-energy-module.py`
- `validate-gold-data.py`
- `update-facility-types.py`

## Quality Checklist

Before delivering the script:

- [ ] Uses `config.json` for org URL and tenant ID
- [ ] Device code auth with callback
- [ ] Entity set names resolved via metadata API (not hardcoded plurals)
- [ ] Lookup maps built with pagination (`@odata.nextLink`)
- [ ] `@odata.bind` syntax for all lookup references
- [ ] Progress logging every 50 records on uploads
- [ ] Error capture with first 10 errors shown
- [ ] Try/except wrapper around main block
- [ ] `input("\nPress Enter to exit...")` at the end
- [ ] UTF-8 stdout/stderr reconfigured at top
