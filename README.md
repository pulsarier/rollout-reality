# rollout-reality

Check who can actually use a feature before announcing it. Compare a release sentence with a reviewed flag snapshot and redacted account records.

Install with **npx skills add pulsarier/rollout-reality --skill rollout-reality** or extract the release into your agent's skills folder. Ask the agent to use rollout-reality to audit a draft announcement against the supplied configuration and propose accurate wording with account-level evidence.

## Try a partial launch

From this directory use Python 3.11+ with the standard library.

    python scripts/audit.py examples/partial.json
    python scripts/audit.py examples/complete.json
    python -m unittest -v

The first command intentionally exits 1. The second exits 0. The [fictional bulletin](examples/notes.md) contains five independent exercises.

| Snapshot | Evidence | Verdict |
| --- | --- | --- |
| [Partial](examples/partial.json) | Of six paid accounts A passes, B misses the bucket cutoff, C has the wrong plan, D is outside the region, E has an older client and G lacks a bucket. F is free. | Contradicted |
| [Complete](examples/complete.json) | All three sampled US Pro accounts on 4.2.0 or later qualify under full rollout. | Consistent in sample |
| [Disabled](examples/disabled.json) | Master switch off despite 100 percent allocation. | Contradicted |
| [Unknown](examples/unknown.json) | Missing assignment for G and missing plan for H. | Inconclusive |
| [Platform](examples/platform.json) | The iOS announcement conflicts with an Android requirement. | Contradicted |

For the partial example replace the universal claim with this wording.

> Search is rolling out to a 10% cohort of US Pro accounts running version 4.2.0 or later.

The 10% threshold selects buckets 0 through 9. One enabled account among six paid accounts reflects this small sample. Actual adoption and successful use require separate evidence.

## Prepare a case

Copy partial.json and review the following fields with the release owner.

- claim holds the original positive statement about every member of a specified audience. snapshot records environment, version or date and evidence source.
- audience encodes who the wording promises access to. Use an empty object for everyone in the input. The agent translates prose. The calculator uses these labels directly.
- flag contains a boolean enabled, integer percent from 0 through 100 and requires for the actual gates. An off switch blocks everyone.
- audience and requires accept plan, platform and region as arrays of exact alternative labels. The minimum field takes a three-part numeric client version such as 4.2.0. All specified conditions must pass.
- accounts contains one row per rollout unit with unique id, optional plan, platform, region, version and bucket. Supply provider-assigned integer buckets from 0 to 99 for this specific feature. Omit unknown fields or use null.

Check the source provider uses this ordering and scale. Resolve overrides, nested flags, plan mappings and time windows before using the model. Each file represents one point in time and one flag. The offline checker reads local JSON and prints aliases. It makes no remote calls.

A known failed gate overrides missing data. Outside means outside the announced audience. Unclassified means uncertain audience membership. Unknown means confirmed membership but unresolved access. In_scope counts enabled, excluded and unknown. Any confirmed exclusion contradicts a universal claim. Without exclusions, missing evidence or an empty audience yields inconclusive. A positive result covers the supplied sample only.

Exit 0 indicates consistent_in_sample, 1 indicates contradicted or inconclusive and 2 indicates an input error.

MIT license
