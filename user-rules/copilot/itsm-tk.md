# ITSM TK

Applies in every VS Code Copilot chat. Follow the section below for each ITSM ticket type.

## NetOps IP request tickets

A ticket that asks NetOps for static IP addresses has a title, one request line, and one entry per address with three fields only: Hostname, Subnet and Purpose.

- Hostname is the name of the resource that takes the address; for a private endpoint, the endpoint name. Subnet is the subnet name and its CIDR. Purpose is a few words.
- Leave out the VNet, resource groups, NIC names, target resource names, firewall notes and explanations.

Example:

```text
Title: Allocate 2 static private endpoint IPs for Litigation (litig) dev

Please allocate one static IP for each private endpoint below.

1. Hostname: pil-dev-litig-sea-pe-kv-01
   Subnet:   DEV-NONSQL-Subnet-01 (172.16.62.0/24)
   Purpose:  Key Vault private endpoint

2. Hostname: pil-dev-litig-sea-pe-postgres-01
   Subnet:   DEV-RDBMS-Subnet-01 (172.16.61.0/24)
   Purpose:  PostgreSQL private endpoint
```
