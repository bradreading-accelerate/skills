---
name: dataverse-entity-discovery
description: >
  Run a structured discovery of any Dataverse entity to understand its schema,
  fields, lookups, option sets, navigation properties (for @odata.bind references),
  many-to-many relationships, and sample records. Use whenever working with a new
  entity for the first time, debugging lookup resolution, finding the exact nav
  property name for a bind, or checking what data already exists in a table.
---

# Dataverse Entity Discovery

Run a structured discovery of any Dataverse entity to understand its schema, relationships, and current data.

## When to Use

- Working with a new entity for the first time
- Debugging lookup resolution or missing fields
- Finding navigation property names for `@odata.bind` references
- Checking option set values for picklist fields
- Understanding what data already exists in a table

## Inputs to Gather

Ask the user:

1. **Entity logical name** — e.g., `msdyn_purchasedenergy`, `msdyn_fugitiveemission`, `{custom_prefix}_carbonoffset`
2. **Discovery depth** — Quick (schema only) or Full (schema + relationships + sample data)?

## Discovery Steps

Run these as a Python script following the [`dataverse-script-scaffold`](../dataverse-script-scaffold/SKILL.md) boilerplate pattern.

### Step 1: Entity Definition

```python
url = f"{BASE}/EntityDefinitions(LogicalName='{ENTITY_NAME}')?$select=LogicalName,EntitySetName,DisplayName,PrimaryIdAttribute,PrimaryNameAttribute,Description"
```

Output: Entity set name, display name, primary key field, primary name field.

### Step 2: All Attributes

```python
url = (
    f"{BASE}/EntityDefinitions(LogicalName='{ENTITY_NAME}')/Attributes"
    "?$select=LogicalName,AttributeType,RequiredLevel,MaxLength,DisplayName,Description"
    "&$filter=IsValidForCreate eq true or IsValidForUpdate eq true"
)
```

Output as a table:

```
  Field Name                    Type           Required    Max Length
  ----------------------------- -------------- ----------- ----------
  msdyn_name                    String         Required    100
  msdyn_quantity                Decimal        None        -
  msdyn_facilityid              Lookup         None        -
  msdyn_dataqualitytype         Picklist       None        -
  ...
```

### Step 3: Lookup Relationships (One-to-Many)

```python
url = (
    f"{BASE}/EntityDefinitions(LogicalName='{ENTITY_NAME}')"
    "/ManyToOneRelationships"
    "?$select=SchemaName,ReferencingAttribute,ReferencedEntity,ReferencedAttribute"
)
```

Output:

```
  Lookup Field              -> Target Entity                    Target Field
  ------------------------- -- -------------------------------- ----------------
  msdyn_facilityid          -> msdyn_facility                   msdyn_facilityid
  msdyn_organizationalunitid -> msdyn_sustainabilityorg...      msdyn_sustain...
  msdyn_quantityunit        -> msdyn_unit                       msdyn_unitid
```

### Step 4: Navigation Properties

For lookup fields, resolve the exact navigation property name needed for `@odata.bind`:

```python
url = (
    f"{BASE}/EntityDefinitions(LogicalName='{ENTITY_NAME}')"
    "?$expand=ManyToOneRelationships($select=SchemaName,ReferencingAttribute,"
    "ReferencedEntity,ReferencingEntityNavigationPropertyName)"
)
```

This gives the exact bind syntax:
```
  msdyn_facilityid@odata.bind -> /msdyn_facilities({guid})
  msdyn_organizationalunitid@odata.bind -> /msdyn_sustainabilityorganizationalunits({guid})
```

### Step 5: Option Set (Picklist) Values

For every Picklist field on the entity:

```python
url = (
    f"{BASE}/EntityDefinitions(LogicalName='{ENTITY_NAME}')"
    f"/Attributes(LogicalName='{FIELD_NAME}')"
    "/Microsoft.Dynamics.CRM.PicklistAttributeMetadata"
    "?$expand=OptionSet($select=Options)"
)
```

Output:

```
  msdyn_dataqualitytype:
    700610000 = Actual
    700610001 = Estimated

  msdyn_energytype:
    700610000 = Electricity
    700610001 = Steam
    ...
```

### Step 6: Many-to-Many Relationships

```python
url = (
    f"{BASE}/EntityDefinitions(LogicalName='{ENTITY_NAME}')"
    "/ManyToManyRelationships"
    "?$select=SchemaName,Entity1LogicalName,Entity2LogicalName,"
    "Entity1NavigationPropertyName,Entity2NavigationPropertyName"
)
```

### Step 7: Sample Records

Query the first 5 records to see actual data shape:

```python
url = f"{BASE}/{entity_set}?$top=5"
```

### Step 8: Record Count

```python
url = f"{BASE}/{entity_set}/$count"
```

## Output Format

Present the discovery results in a clear, structured format:

```
======================================================================
ENTITY DISCOVERY: msdyn_fugitiveemission
======================================================================

  Display Name:    Fugitive Emission
  Entity Set:      msdyn_fugitiveemissions
  Primary Key:     msdyn_fugitiveemissionid
  Primary Name:    msdyn_name
  Record Count:    592

----------------------------------------------------------------------
ATTRIBUTES (showing create/update-valid fields)
----------------------------------------------------------------------

  [Table of fields]

----------------------------------------------------------------------
LOOKUPS (Many-to-One Relationships)
----------------------------------------------------------------------

  [Table of lookup relationships with bind syntax]

----------------------------------------------------------------------
OPTION SETS
----------------------------------------------------------------------

  [Each picklist field with values]

----------------------------------------------------------------------
SAMPLE RECORDS (first 3)
----------------------------------------------------------------------

  [JSON of sample records]

======================================================================
```

## Tips

- Custom entities (under a client custom prefix) don't always follow standard pluralization. Always resolve via `EntityDefinitions` metadata.
- Some polymorphic lookups (like factor mapping `msdyn_referencedataid`) have complex nav prop names that include the target entity twice. The discovery will show these.
- Active record filter varies: reference tables use `statecode eq 0`, activity tables may use different conventions in Lakehouse vs API.
