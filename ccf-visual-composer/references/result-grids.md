# One comparison grid, two views

When the user wants a styled results table, or a compact plot comparing the same metrics, reuse the actual measured cells. Keep a selected template or existing table intact for a local edit. A paper's source table can stay in its original format. The optional grid below is for new tables or jointly rendered outputs. It neither runs training nor chooses a protocol.

```bash
python <visual>/resources/python/ccfa_results.py results.json --tex table.tex --style ribbon --plot comparison.png --width-mm 183
```

Request only the outputs needed. When requesting both files together the helper prepares both, then restores the prior table if publishing the plot fails. The LaTeX fragment uses `booktabs`, plus `xcolor` with table support for color. Insert it inside the manuscript's float, with a caption and label in the venue's position. It needs only Python. The PNG also needs Matplotlib and NumPy. Use the actual slot width. Use `--font comic` only when requested. For CJK, use a compatible engine and fonts.

| Form | Good use |
| --- | --- |
| `ribbon` | Grouped tasks and protocol bands. Pale teal with bold marks leaders, warm with an underline marks second distinct values in columns with three or more distinct results. Both survive monochrome. |
| `ink` | Black-only table with the same ranking logic. |
| `bars` | Inline lengths on explicit zero-based domains, useful for budget or latency columns. The length encodes magnitude even for a lower-is-better metric. Label the scale. |
| `--plot` | One aligned row per method across metric-specific dot tracks. Read the endpoints and arrows above each track. Diamonds identify numerical leaders. Named intervals add whiskers. Incompatible protocol blocks remain separate. |

Here is a synthetic input for trying the command. Change every illustration value and label when using actual results.

```json
{
  "stub":"Method",
  "metrics":[
    {"group":"Retrieval","name":"R@1 (%)","direction":"up","domain":[0,100]},
    {"group":"Transfer","name":"Accuracy (%)","direction":"up","domain":[0,100]},
    {"group":"Inference","name":"Time (ms)","direction":"down","domain":[0,40]}
  ],
  "blocks":[
    {"name":"Matched budget","rows":[
      ["Pooled",51.4,55.1,24],
      ["Local",52.2,60.7,19],
      ["Ordered",55.3,60.7,21]
    ]},
    {"name":"External data · separate split","rank":false,"rows":[
      ["Published",62.5,null,"N/A"]
    ]}
  ],
  "note":"Synthetic example. A dash means pending. N/A means inapplicable."
}
```

Use a single declared protocol per block, with comparable rows unless `rank` is false. Each metric names its group and units as applicable. Set `direction` to `up`, `down` or `none`. Use `null` for pending, `"N/A"` for inapplicable, and the number 0 only for a measurement of zero. Supply decimal strings when preserving original precision or exponent spelling. To show a supplied interval, declare for example `"interval":"95% CI"` on the metric and give `{"value":54,"low":51,"high":57}` in the corresponding cell. An interval must contain its estimate in this renderer. A named interval requires at least one supplied interval in that column. Label any point-only entries in the caption. It does not infer significance, pair identities or missing intervals. Use a dedicated template for other summaries or long row annotations.

Use explicit domains when comparing multiple graphics. In their absence the dot tracks span observed estimates and endpoints. No axis joins different units. If a column is completely pending, keep it in the requested table and prefer a supported view for the figure. Align values, names and scale labels, compile in the actual template, and inspect at final size. For dense tables shorten labels or regroup by question before reducing type. Keep caption text and notes consistent with the selected presentation.
