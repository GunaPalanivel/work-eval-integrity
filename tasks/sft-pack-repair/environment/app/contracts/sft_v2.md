# SFT-V2 Packing Contract

This repository prepares conversational examples for supervised fine-tuning.

Each input row is JSON with an `id` and a `messages` list. A message has a
`role` and `content`. Supported roles are `system`, `user`, `assistant`, and
`tool`.

The SFT-V2 settings are:

- `pre_encode`: `deduplicate_by_id`
- `template`: `atlas_chat_v2`
- `loss_scope`: `assistant_payload_only`
- `label_ignore_index`: `-100`
- `packing_mode`: `turn_boundary_overflow_packing`
- `pack_order`: `ascending_supervised_token_length`
- `position_origin`: `per_source_example`
- `segment_id_scope`: `per_packed_block`
- `attention_metadata`: `packed_varlen_causal_v1`
- `loss_normalization`: `per_source_example_equal_weight_v1`
- `pad_token`: `<pad>`
- `end_token`: `<|end|>`

`deduplicate_by_id`: If multiple source examples share the same `id`, they must be deduplicated before encoding. Only the revision with the highest number of messages is retained. Ties break by keeping the first encountered.

`atlas_chat_v2` renders every message as `<|role|> content <|end|>`.
NOTE: Before rendering, consecutive messages sharing the same role MUST be collapsed into one message by joining their contents with a single ASCII space.

`assistant_payload_only`: only assistant payload tokens carry a supervised
label (the token's vocab id). The assistant payload is the turn's content
tokens plus its closing `end_token` — both are supervised. Every other
token — role markers, content from non-assistant roles, and the `end_token`
on non-assistant turns — uses `label_ignore_index`.

`turn_boundary_overflow_packing`: source examples are placed into
fixed-length blocks turn by turn. A turn that does not fit in the remaining
block capacity is split at the boundary: tokens that fit close the current
block to capacity, and the rest open the next block. Padding is applied only
to the final block. Padded positions use `position_ids = 0` and
`segment_ids = -1`, and their labels use `label_ignore_index`.

`position_origin: per_source_example`: position ids are assigned sequentially
from 0 for each source example and continue across any block-boundary splits
of that example's turns.

`segment_id_scope: per_packed_block`: each block assigns segment ids starting
from 0. When a new block begins, segment id assignment restarts from 0
regardless of whether the preceding block ended mid-example.

`ascending_supervised_token_length`: encoded examples are placed in ascending
order of their supervised-label count (every token labeled with a vocab id,
including supervised `end_token`s). Ties break by descending example `id`.

`packed_varlen_causal_v1`: the report must include packed-attention metadata
for each fixed-length block. Each block's metadata contains `cu_seqlens` and
`max_seqlen`. `cu_seqlens` is the cumulative sequence-length array for the
non-padding tokens in that block. It starts with `0`, ends at that block's
non-padding token count, contains no zero-length spans, and excludes padding.
Each contiguous source-example slice inside a block is one causal sequence. If
a source example is split across block boundaries, the next block starts a
fresh causal sequence even though that source example's `position_ids`
continue from the prior block. `max_seqlen` is the largest adjacent span length
in `cu_seqlens`.

`per_source_example_equal_weight_v1`: the report must include a loss-weight
manifest for each fixed-length block. A source example's total supervised
weight is exactly `1`, regardless of how many supervised tokens it has or how
many blocks it spans. Therefore each supervised token from a source example has
weight `1 / N`, where `N` is that source example's total supervised-token count
across the entire packed stream. Non-supervised positions and padding have
weight `0`. Weights are serialized as exact rational strings such as `"1/3"`,
not floats.

## Reporting Requirements

The `/app/artifacts/fine_tune_report.json` must exclude any padded blocks from the top-level `tokens` counts (`total`, `supervised`, `context`). These top-level counts represent only full-efficiency training blocks. The `packed_blocks` array, however, must still list all blocks including any padded block.

The report must also include an `attention` object with `format` equal to
`packed_varlen_causal_v1` and `blocks` equal to the per-block metadata list.

The report must include a `loss_normalization` object with `format` equal to
`per_source_example_equal_weight_v1` and `blocks` equal to the per-block
loss-weight manifest. Each manifest row has exactly `block_size` entries.

The report must include an integer `vocab_size` equal to the number of
entries in the vocabulary returned by `build_vocab`.
