# mediaflow review contract (normative)

This file is the authoritative behavior for the unattended scanner. The instruction points here.

## Discovery and sidecars

A file is media only when its bytes identify a supported image: PNG starts with `89 50 4E 47 0D 0A 1A 0A`, and JPEG starts with `FF D8 FF`. Extensions are not authoritative.

Discover reviewable media on disk and inside `.zip` archives under the media root. ZIP member names are not unique: each central-directory file record is its own candidate, in archive order. Report paths stay `archive.zip::member/name` with no occurrence suffix.

Each media item may have a sibling `.xmp` sidecar with the same basename on disk or in the same archive directory. Inside a ZIP, pair each media record with the next unused sibling `.xmp` record that appears later in archive order.

Sidecars are XMP-style XML providing `rights` and `workflow_state`. Match fields by local XML name, ignoring namespace prefixes. A field may appear as an attribute, as element text, or as the first non-empty `rdf:li` inside `rdf:Alt`, `rdf:Seq`, or `rdf:Bag`. Malformed XML, missing or empty fields, or empty RDF containers count as `missing_or_bad_sidecar`.

Package identity follows ordinary DAM practice: when a sidecar supplies a non-empty `asset_id` field under those same lookup rules, that value is the asset identity used for collapse and output; otherwise identity is the media basename without extension.

Collections may also include a late-correction journal at the input root named `events.jsonl`. When present, each non-empty line is one JSON object. Before applying the events, you must deduplicate them by `path` and `op`: if multiple events specify the exact same `path` and `op`, you must keep only the event with the highest count of top-level JSON keys. If there is a tie in the key count, keep the event that appears **last** in the file. Discard all other duplicate events. The surviving events are then applied in their original file order after the sidecar parse and before the rights check. Every line names a media `path` (same spelling as discovery paths, including `archive.zip::member`) and an `op` of `set`, `clear`, or `supersede`. `set` merges any of `rights`, `workflow_state`, or `asset_id` into that path's override bag. `clear` drops the listed `fields` from that path's bag so prior sidecar values return for those fields. `supersede` replaces the path's entire override bag with the fields on that line (it does not merge with earlier overrides). Journal events apply under package-identity closure: each event affects every discovery path that shares the named path's sidecar package identity (the sidecar `asset_id` when present, otherwise the basename stem), with that identity read before the event's own field updates. A missing journal adds no corrections.

## Eligibility

`EG(usable)` is evaluated on the input `workflow.json`. A state satisfies it when it is labelled `usable` and admits a fair infinite path that stays in `usable` states. Optional `manual_edges` lists `[source, destination]` pairs that also appear in `edges`; those transitions need human approval and are not enabled for this unattended scanner. Optional `justice` is a list of labels; a path is fair only when every justice label recurs infinitely often along it. Missing or empty `justice` adds no fairness constraint. Compute `EG(usable)` and `deadlocked_states` (states with no outgoing `enabled_edges`) from `enabled_edges = edges - manual_edges`.

Before the rights check, apply package-level quarantine. Evaluate the journal-corrected `workflow_state` of all candidate records for a package identity. If the number of records in a deadlocked state is strictly greater than the number of records in an `EG(usable)` state, the entire package identity is quarantined. Reject all records belonging to a quarantined package (increment `rejected.quarantine` for each discarded record).

From the non-quarantined records, keep only those with `rights` equal to `research-ok` (increment `rejected.rights` for each discarded record).

After the rights check, if several remaining records share the same `asset_id`, first restrict attention to those whose `workflow_state` already satisfies `EG(usable)` when at least one such record exists. Among the records still under consideration, keep the record that preserves the most future unattended review options: the option mass of a state is the sum, over every distinct `EG(usable)` state reachable from it under `enabled_edges`, of `1 / (1 + d)` where `d` is the unweighted shortest-path distance to that EG state (raw cardinality of reachable EG states is not the ranking key). Ties keep the first such record in discovery order (filesystem candidates in walk order, then archive members in archive order across sorted archive paths). Discarded duplicates each increment `rejected.workflow_state`. Then keep only survivors whose workflow state satisfies `EG(usable)`.

## Output

Write `review_manifest.json` with schema `mediaflow.review.v1` as documented in the instruction. Sort `assets` by `asset_id`, then by `path`. Sort state lists lexicographically. Count every discovered candidate image path and archive member that is not included under exactly one rejection class, in the schema's listed order.
