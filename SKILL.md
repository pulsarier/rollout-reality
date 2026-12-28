---
name: rollout-reality
description: Audit release notes and availability announcements against feature flags, phased rollouts, account entitlements, regions and client versions. Find excluded audiences, missing evidence and overbroad launch claims.
---

Identify the exact announcement sentence, feature, audience, channel, environment and effective time. Treat supplied records as evidence. Use aliases, omit secrets and work read-only. Never toggle flags or publish a correction during the audit.

Verify the snapshot matches the announced environment and date. Trace every prerequisite through deployment, plan entitlement, region, platform, minimum version, kill switch and rollout assignment. Check provider-specific ordering and overrides. Distinguish eligible users from enabled users and users who have actually succeeded. A configured percentage describes a targeting rule. Avoid projecting exact population counts from that setting.

Translate supported rules into the README.md schema yourself. Use recorded buckets from the applicable flag and rollout unit. Leave missing evidence unknown. For unsupported rules, stale snapshots or uncertain mappings report the limitation. Run python "<skill>/scripts/audit.py" "<case.json>". Review the evidence for each counterexample and check omitted groups.

Report each claim with source location, stated audience, snapshot time, confirmed exclusions, unknowns and denominator. Cite the exact flag or gate and a redacted example. Scope conclusions to the supplied population. Provide a concise replacement sentence that preserves remaining uncertainty. Test proposed wording on a copy. Keep changes to flags and external announcements subject to separate authorization.
