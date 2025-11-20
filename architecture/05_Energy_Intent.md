# Energy Intent

## Overview

A digital representation of energy demand or requirements, expressing what a consumer needs, along with preferred conditions, constraints, and acceptable terms. Intents articulate the "ask" side of energy transactions.

## Key Points

- **Purpose**: Structured, machine-readable format for expressing demand
- **Range**: From simple ("charge my EV") to complex ("20 kWh solar energy between 6-9 PM at ₹7/kWh or less")
- **Actions**: Expressed through Beckn Protocol `discover` (broad search) and `select` (specific choice)

## Intent Components

**Discovery Intent**
- Spatial filters: Geographic constraints (location + radius)
- Attribute filters: Resource specifications (connector type, power rating)
- Temporal filters: Time windows, availability requirements

**Selection Intent**
- Specific resource ID
- Quantity (kWh, duration)
- Accepted pricing
- Fulfillment mode

## Examples

**Simple**: "Find CCS2 chargers within 10km"
```json
{
  "spatial": [{
    "geometry": {"coordinates": [77.59, 12.94]},
    "distanceMeters": 10000
  }],
  "filters": {
    "expression": "$[?(@.connectorType == 'CCS2')]"
  }
}
```

**Complex**: "Buy 10 kWh solar from certified neighbors, 2-4 PM, max ₹6/kWh"
```json
{
  "spatial": [{"distanceMeters": 2000}],
  "filters": {
    "expression": "$[?(@.energyType == 'solar' && @.price <= 6.0 && @.certified)]"
  },
  "temporal": {
    "deliveryWindow": {"startTime": "14:00", "endTime": "16:00"}
  }
}
```

## Learn More

For comprehensive documentation, see [Energy Intent - DEG Architecture](https://github.com/Beckn-One/DEG/blob/main/architecture/Energy%20intent.md).
