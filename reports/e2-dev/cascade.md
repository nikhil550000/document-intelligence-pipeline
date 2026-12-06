# e2-dev: cascades

| Configuration | Micro F1 | Sent on | Cost per 1,000 | Straight-through |
|---|---|---|---|---|
| `pdfium-deepseek-flash-dev-01a24ca3-1144-72e0-9a64-5fef9725a2d1` alone | 84.0 (81.9 to 85.8) | - | $6.75 | 99.0% |
| `pdfium-glm-5p3-dev-01a24ca3-5969-7818-bb1c-b66234980987` alone | 80.7 (77.9 to 83.0) | - | $31.68 | 97.9% |
| `pdfium-deepseek-flash-dev-01a24ca3-1144-72e0-9a64-5fef9725a2d1`, then `pdfium-glm-5p3-dev-01a24ca3-5969-7818-bb1c-b66234980987` | 84.1 (82.0 to 85.8) | 1 of 96 | $8.63 | 99.0% |
| `pdfium-deepseek-flash-dev-01a24ca3-1144-72e0-9a64-5fef9725a2d1` alone | 84.0 (81.9 to 85.8) | - | $6.75 | 99.0% |
| `pdfium-kimi-k3-dev-01a24ca3-a4a1-76c9-b9a4-2a506b44ffe4` alone | 83.7 (80.9 to 85.8) | - | $84.53 | 96.9% |
| `pdfium-deepseek-flash-dev-01a24ca3-1144-72e0-9a64-5fef9725a2d1`, then `pdfium-kimi-k3-dev-01a24ca3-a4a1-76c9-b9a4-2a506b44ffe4` | 84.0 (81.9 to 85.8) | 1 of 96 | $10.42 | 99.0% |

A cascade sends every contract to the first model and only those that would go to a reviewer (for review, or failed) to the second, whose record is then kept. Worked out from the two runs' stored results, with no new call. Its cost is the first model's for every contract, the second's for those sent on, and the machine time of reading each text once. F1 in percent, with its 95% interval from the contracts drawn again.

- `pdfium-deepseek-flash-dev-01a24ca3-1144-72e0-9a64-5fef9725a2d1`, then `pdfium-glm-5p3-dev-01a24ca3-5969-7818-bb1c-b66234980987`: micro F1 +3.4 (+1.9 to +5.4) points against `pdfium-glm-5p3-dev-01a24ca3-5969-7818-bb1c-b66234980987` alone, with its 95% interval on the same drawn contracts.
- `pdfium-deepseek-flash-dev-01a24ca3-1144-72e0-9a64-5fef9725a2d1`, then `pdfium-kimi-k3-dev-01a24ca3-a4a1-76c9-b9a4-2a506b44ffe4`: micro F1 +0.4 (-1.2 to +2.6) points against `pdfium-kimi-k3-dev-01a24ca3-a4a1-76c9-b9a4-2a506b44ffe4` alone, with its 95% interval on the same drawn contracts.
