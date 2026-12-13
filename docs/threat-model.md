# Threat model
The untrusted requester can submit arbitrary action, resource and context fields. The trusted local gateway owns the policy and simulator. Unknown targets, mismatched services and unlisted actions are denied. Context cannot grant permissions.

Out of scope: authenticated identities, direct network access, process compromise, policy tampering, audit tampering, real resource provenance, harmful permitted actions and denial of service. The simulator is not a containment boundary. The service field is self-reported; the baseline is only a simulated service allowlist.
