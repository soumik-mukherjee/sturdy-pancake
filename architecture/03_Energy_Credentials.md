# Energy Credentials

## Overview

Digital attestations tied to Energy Resource Addresses that provide verifiable claims about resources - such as green energy certification, ownership status, maintenance logs, subsidy eligibility, and transaction history.

## Key Points

- **Standard**: Can be based on W3C Verifiable Credentials Data Model
- **Components**: Issuer (certification body, utility, government), Holder (resource owner), Verifier (marketplace, app)
- **Properties**: Cryptographically secure, privacy-preserving (selective disclosure), machine-verifiable, decentralized, revocable

## Types of Credentials

**Resource Certification**
- Green energy certification
- Safety standards compliance (IEC 62196, UL)
- Capacity attestations

**Authorization**
- Grid interconnection approval
- Ownership proof
- Operating licenses

**Financial**
- Subsidy eligibility (DBT linkage)
- Payment credentials
- Credit worthiness

## Example Structure

```json
{
  "@context": ["https://www.w3.org/2018/credentials/v1"],
  "type": ["VerifiableCredential", "GreenEnergyCertificate"],
  "issuer": "did:example:renewable-authority",
  "credentialSubject": {
    "id": "did:deg:household-solar-001",
    "era": "household-solar-001.greenenergy.example.com",
    "energySource": "solar",
    "installedCapacity": "5kW"
  },
  "proof": {
    "type": "Ed25519Signature2020",
    "proofValue": "z3FXQ..."
  }
}
```

## Learn More

For comprehensive documentation, see [Energy Credentials - DEG Architecture](https://github.com/Beckn-One/DEG/blob/main/architecture/Energy%20credentials.md).
