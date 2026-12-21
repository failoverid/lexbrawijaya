n = 15 terjawab + 10 tak terjawab (qrels_human.jsonl)

| ablation | config | verdict_acc | false_conf | ev_recall | cit_prec | latency / ctx |
|---|---|---|---|---|---|---|
| A3: no-verifier (B3) | B3 | 0.4 | 0 | 0.967 | 0.51 | 0.111 |
| A3: verifier+repair (B4) | B4 | 0.4 | 0 | 0.967 | 0.51 | 0.049 |
| A5: without-tool (B4) | B4 | 0.4 | 0 | 0.967 | 0.51 | 0.052 |
| A5: with-tool (B6) | B6 | 0.4 | 0 | 0.967 | 0.51 | 0.061 |
| A6: fixed-retrieval (B2) | B2 | 0.4 | 0 | 0.833 | 0.354 | 0.032 |
| A6: adaptive-retrieval (B4) | B4 | 0.4 | 0 | 0.967 | 0.51 | 0.049 |
| A7: budget-low (~2k) | top_k=2 | - | - | 0.333 | - | ctx=7220ch |
| A7: budget-high (~6k) | top_k=5 | - | - | 0.4 | - | ctx=14334ch |
