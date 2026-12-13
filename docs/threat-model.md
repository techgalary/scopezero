# Threat model
The untrusted requester can submit arbitrary action, resource and context fields. The trusted local gateway owns the policy and simulator. Unknown targets, mismatched services and unlisted actions are denied. Context cannot grant permissions.

Out of scope: authenticated identities, direct network access, process compromise, policy tampering, audit tampering, real resource provenance, harmful permitted actions and denial of service. The simulator is not a containment boundary. The service field is self-reported; the baseline is only a simulated service allowlist.

## v0.2 lab boundary
The gateway binds a single configured agent identity to a bearer token. The internal Compose network and absence of external credentials reduce direct access in this lab; host compromise, Docker escape, credential theft, malicious gateway code and real external services are outside the tested boundary. A reserved-address connection failure is only a smoke check. Authentication failures are not recorded in the action audit log.
