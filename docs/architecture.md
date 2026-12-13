# Architecture
Request -> gateway -> resource registry and policy engine -> audit decision -> simulated tool execution (allow only). Denials never invoke the simulator. Audit failure prevents execution. Policy is loaded at startup from YAML. Audit records decisions, not execution outcomes. The gateway does not inspect HTTPS or enforce network isolation.
