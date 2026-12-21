n query = 50 (qrels: benchmark/qrels_human.jsonl)

| sistem | recall@5 | recall@10 | ndcg@10 | mrr@10 | ctx_chars_top5 | n_chunks | latency_ms |
|---|---|---|---|---|---|---|---|
| naive/bm25 | 0.52 | 0.58 | 0.447 | 0.429 | 2966 | 54106 | 79 |
| structure/bm25 | 0.67 | 0.8 | 0.602 | 0.558 | 12343 | 15845 | 34 |
| structure/hybrid | 0.67 | 0.8 | 0.602 | 0.558 | 12343 | 15845 | 27 |
| structure/hybrid+waktu (B3) | 0.73 | 0.81 | 0.641 | 0.615 | 10415 | 15845 | 31 |
| hier/hybrid+waktu | 0.73 | 0.83 | 0.657 | 0.63 | 7683 | 19122 | 28 |
