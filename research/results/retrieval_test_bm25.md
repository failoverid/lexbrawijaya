n query = 95 (qrels: benchmark/qrels_human.jsonl)

| sistem | recall@5 | recall@10 | ndcg@10 | mrr@10 | ctx_chars_top5 | n_chunks | latency_ms |
|---|---|---|---|---|---|---|---|
| naive/bm25 | 0.368 | 0.474 | 0.335 | 0.297 | 2986 | 54106 | 54 |
| structure/bm25 | 0.732 | 0.779 | 0.616 | 0.566 | 11144 | 15845 | 24 |
| structure/hybrid | 0.732 | 0.779 | 0.616 | 0.566 | 11144 | 15845 | 28 |
| structure/hybrid+waktu (B3) | 0.784 | 0.832 | 0.684 | 0.652 | 14673 | 15845 | 24 |
| hier/hybrid+waktu | 0.795 | 0.832 | 0.692 | 0.662 | 11738 | 19122 | 31 |
