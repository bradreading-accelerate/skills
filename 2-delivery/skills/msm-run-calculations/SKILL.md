---
name: msm-run-calculations
description: >
  List available Microsoft Sustainability Manager (MSM) calculation profiles, trigger
  one or more calculation jobs, poll until complete, and verify the emissions output.
  Use after importing activity data, when re-running calculations after fixing factor
  mappings or profiles, or when verifying that a new calculation model is producing
  expected emissions.
---

# MSM Calculation Job Runner

List available calculation profiles, run one or more, poll until complete, and verify emissions output.

## When to Use

- After importing activity data and needing to trigger the calculation engine
- Running calculations for a specific period or profile
- Verifying that a new calculation model/profile is working correctly
- Re-running calculations after fixing factor mappings or profiles

## Inputs to Gather

Ask the user:

1. **Which profiles?** — Specific profile name(s), or list all and let them choose?
2. **Verification period** — Date range to check emissions after calc completes (e.g., "Jul 2025")
3. **Run all or select?** — Run a single profile or multiple in sequence?

## Script Structure

Generate a script following the [`dataverse-script-scaffold`](../dataverse-script-scaffold/SKILL.md) boilerplate, then add:

### Step 1: List Available Profiles

```python
profiles = api_get(
    f"{BASE}/msdyn_calculationprofiles"
    "?$select=msdyn_calculationprofileid,msdyn_name,statecode"
    "&$filter=statecode eq 0"
    "&$orderby=msdyn_name"
    "&$top=100"
)

log("Available calculation profiles:")
log(f"  {'#':>3}  {'Profile Name':<60}  {'ID'}")
log(f"  {'---':>3}  {'-'*60}  {'-'*36}")
for i, p in enumerate(profiles, 1):
    log(f"  {i:>3}  {p['msdyn_name']:<60}  {p['msdyn_calculationprofileid']}")
```

### Step 2: Trigger Calculation Job

```python
job_payload = {
    "msdyn_CalculationProfile@odata.bind": f"/msdyn_calculationprofiles({profile_id})",
}

resp = api_post('msdyn_calculationjobs', job_payload)
# Extract job ID from OData-EntityId header
location = resp.headers.get('OData-EntityId', '')
job_id = location.split('(')[-1].rstrip(')')
```

### Step 3: Poll Until Complete

```python
STATUS_LABELS = {
    700610000: 'Draft',
    700610001: 'Running',
    700610002: 'Pending',
    700610003: 'Completed',
    700610004: 'Failed',
    700610005: 'Completed with Errors',
}
TERMINAL_STATUSES = {700610003, 700610004, 700610005}

max_wait = 300  # 5 minutes
poll_interval = 10
elapsed = 0

while elapsed < max_wait:
    time.sleep(poll_interval)
    elapsed += poll_interval

    job = api_get(
        f"msdyn_calculationjobs({job_id})?"
        "$select=msdyn_name,msdyn_status,msdyn_errormessage,"
        "msdyn_successfulactivities,msdyn_failedactivities,"
        "msdyn_excludedactivities,msdyn_totalrecordcount"
    )

    status = job.get('msdyn_status')
    status_label = STATUS_LABELS.get(status, f'Unknown({status})')
    log(f"  [{elapsed}s] {status_label} | "
        f"Success: {job.get('msdyn_successfulactivities', 0)} | "
        f"Failed: {job.get('msdyn_failedactivities', 0)} | "
        f"Excluded: {job.get('msdyn_excludedactivities', 0)}")

    if status in TERMINAL_STATUSES:
        break
```

### Step 4: Verify Emissions Output

```python
emissions = api_get(
    f"{BASE}/msdyn_emissions"
    f"?$filter=msdyn_transactiondate ge {start_date}T00:00:00Z"
    f" and msdyn_transactiondate lt {end_date}T00:00:00Z"
    "&$select=msdyn_name,msdyn_co2e,msdyn_co2,msdyn_ch4,msdyn_n2o,"
    "msdyn_activityname,_msdyn_facilityid_value,msdyn_isbiogenic"
    "&$orderby=msdyn_co2e desc"
    "&$top=100"
)

total_co2e = sum(e.get('msdyn_co2e', 0) or 0 for e in emissions)
log(f"  Emissions found: {len(emissions)}")
log(f"  Total CO2e: {total_co2e:.4f}")
```

### Step 5: Multi-Profile Sequential Run

If running multiple profiles:

```python
results = []
for profile_name, profile_id in profiles_to_run:
    log(f"\n{'='*60}")
    log(f"Running: {profile_name}")
    log(f"{'='*60}")

    # Trigger, poll, collect result
    ...
    results.append({
        'profile': profile_name,
        'status': final_status,
        'success': success_count,
        'failed': failed_count,
    })

# Summary table
log(f"\n{'='*60}")
log(f"CALCULATION RUN SUMMARY")
log(f"{'='*60}")
log(f"  {'Profile':<50} {'Status':<20} {'OK':>5} {'Fail':>5}")
for r in results:
    log(f"  {r['profile']:<50} {r['status']:<20} {r['success']:>5} {r['failed']:>5}")
```

## Error Handling

- If job status is "Failed": show `msdyn_errormessage`
- If "Completed with Errors": show error message + which activities failed
- If timeout after 5 minutes: warn user, show job ID for manual checking
- Common issues:
  - Missing factor mappings (factor not found for activity's material/fuel type)
  - Profile filter doesn't match any activity records
  - CIT or unit mismatch between activity data and factor mapping
