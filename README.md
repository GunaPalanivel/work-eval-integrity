# Work Eval Integrity

Work Eval Integrity is a Harbor dataset of twelve agent tasks. A task is in the set only when the reference solution scores `1`, doing nothing scores below `1`, and a solver failure counts only when a separate judge calls it the agent's. The full screen is in [docs/acceptance.md](docs/acceptance.md).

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

## Run a task

Install [Harbor](https://harborframework.com/docs), then from this repository:

```bash
harbor run -p tasks/<slug> -a oracle
harbor run -p tasks/<slug> -a nop
```

Oracle must report reward `1`. Nop must report reward below `1`. The dataset id is `gunapalanivel/work-eval-integrity` in [tasks/dataset.toml](tasks/dataset.toml).

## Citation

If you use this dataset, cite it with the metadata in [CITATION.cff](CITATION.cff).
