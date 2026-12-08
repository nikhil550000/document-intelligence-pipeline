# m8-split-dev: merged records against whole ones

The merged records of `pdfium-deepseek-flash-split-dev-long-01a253f5-f769-790a-884e-9bdfca8b8330` against the records of the whole contracts in `pdfium-deepseek-flash-dev-long-01a25403-3733-7fb2-ae3c-5a0bef22c371`, for the 70 contracts both answered, field by field. Agrees: the same answer by the scorer's comparison, or both empty. Adds: only the merged record answers. Misses: only the whole contract's record answers. Differs: both answer, not the same; for the parties, names both added and missed. A clause found absent counts as empty, as in the scorer.

| Field type | Fields | agrees | adds | misses | differs |
|---|---|---|---|---|---|
| text | 70 | 69 | 0 | 0 | 1 |
| entity_list | 70 | 59 | 9 | 0 | 2 |
| date | 210 | 192 | 8 | 8 | 2 |
| duration | 140 | 139 | 1 | 0 | 0 |
| jurisdiction | 70 | 69 | 0 | 0 | 1 |
| clause | 2310 | 2213 | 48 | 49 | 0 |
| all | 2870 | 2741 | 66 | 57 | 6 |

## Parts that disagree

Fields on which a contract's parts gave different values, the earliest part's kept: 10 in all.

| Field | Contracts |
|---|---|
| effective_date | 4 |
| governing_law | 2 |
| document_name | 1 |
| expiration_date | 1 |
| renewal_term | 1 |
| notice_to_terminate_renewal | 1 |

## Cost

| Run | Contracts | Requests | Tokens in | Tokens out | Cost |
|---|---|---|---|---|---|
| `pdfium-deepseek-flash-dev-long-01a25403-3733-7fb2-ae3c-5a0bef22c371` | 70 | 70 | 1,899,634 | 117,246 | $0.58 |
| `pdfium-deepseek-flash-split-dev-long-01a253f5-f769-790a-884e-9bdfca8b8330` | 70 | 323 | 3,599,978 | 347,008 | $0.88 |

At list price, cached answers counted too. In parts, these contracts cost 1.52 times as much: the prompt is sent with every part, and every part gives a whole record.
