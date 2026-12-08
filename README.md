# Work Eval Integrity

Work Eval Integrity is a Harbor dataset of twelve agent tasks. The baseline packages are available now. The release is in progress, and local checks will be recorded as they run.

The author reports that all twelve final source revisions passed the original hosted review pipeline. The hosted pipeline and its full run records are no longer available for replay here. See [the review protocol and evidence limits](docs/acceptance.md).

## Tasks

| Task | Category | Description |
| --- | --- | --- |
| [fix-gae-bootstrap](tasks/fix-gae-bootstrap) | Model Training and ML Infrastructure | Fix silent GAE bootstrap masking in a PPO rollout post-processor and emit a metrics audit. |
| [software-rasterizer](tasks/software-rasterizer) | games_puzzles_and_interactive_simulation | Fix a nearly-complete CPU 3D software rasterizer with homogeneous clipping and perspective-correct texturing. |
| [dependency-resolver-audit](tasks/dependency-resolver-audit) | Build Dependency and Release Management | Fix a custom Python dependency resolver that merges constraints globally, locks versions too early, and skips backtracking. |
| [graph-impact-reach](tasks/graph-impact-reach) | Data Querying and Databases | Fix bitemporal semantic graph blast-radius reachability over a knowledge graph export. |
| [audit-ledger-reconciliation](tasks/audit-ledger-reconciliation) | Regulated Knowledge Work and Business Operations | Repair a double-entry audit ledger reconciliation engine to enforce exact debit/credit parity and unconditional verification logging. |
| [sft-pack-repair](tasks/sft-pack-repair) | Model Training and ML Infrastructure | Repair a conversational SFT packer so labels, packed boundaries, attention metadata, and loss weights are preserved. |
| [desk-accrual](tasks/desk-accrual) | software_engineering | Repair desk coupon accrual so market conventions compose with net-position compression. |
| [mediaflow-review](tasks/mediaflow-review) | File and Media Operations | Repair a media archive scanner with XMP workflow filtering. |
| [deadlock-semantics](tasks/deadlock-semantics) | Machine Learning and AI | Repair batching, tracking, and liveness in a multi-camera replay pipeline. |
| [osv-sbom-match](tasks/osv-sbom-match) | Security | Match SBOM components against an offline OSV advisory feed using per-ecosystem version ordering and OSV range-event semantics. |
| [pricing-rollout-readout](tasks/pricing-rollout-readout) | Data Science and Reporting | Compute the overall and per-market causal readout for a multi-market pricing-page A/B rollout from raw order and assignment exports. |
| [item-family-resolver](tasks/item-family-resolver) | Regulated Knowledge Work and Business Operations | Decide whether each stored file may be destroyed by folding holds and retention against the item the file belongs to. |

## Optional local checks

The manifest at [tasks/dataset.toml](tasks/dataset.toml) lists the packages for `gunapalanivel/work-eval-integrity`. To try the reference solution and no-op on one task, install [Harbor](https://harborframework.com/docs) and Docker, then run:

```bash
harbor run -p tasks/fix-gae-bootstrap -a oracle
harbor run -p tasks/fix-gae-bootstrap -a nop
```

These controls do not use a paid model or reproduce hosted review. The expected rewards are `1` for the reference solution and below `1` for the no-op. An execution error or missing reward is not a no-op pass.

## Citation

If you use this dataset, cite it with the metadata in [CITATION.cff](CITATION.cff).
