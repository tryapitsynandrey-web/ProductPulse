# Generated Artifacts Policy

[← Back to README](../README.md)

This repository generates several artifacts automatically through the
`make run` pipeline. Below is the official Git policy for managing these
artifacts to balance repository hygiene with portfolio demonstration value.

## Artifact Classification

| Path | Current status | Recommended Git policy | Reason |
| --- | --- | --- | --- |
| `data/local/*.db` | Ignored | Ignored | Local database. |
| `data/synthetic/*.csv` | Tracked | Tracked | Demo data. |
| `data/processed/*.csv` | Tracked | Tracked | Demo data. |
| `data/exports/*.csv` | Tracked | Tracked | Demo data. |
| `reports/*.md` | Tracked | Tracked | Demo reports. |

## Handling Noisy Diffs

Because the CSVs and Markdown reports are kept tracked as "demo snapshots",
rerunning the pipeline (`make run`) locally will generate high-volume
diffs (e.g., thousands of lines changed in `.csv` files).

**Developer Guidelines:**

1. **Local Development:** Feel free to run the pipeline.
2. **Committing Changes:** Do *not* commit changes to `data/` or `reports/`
   unless you are deliberately updating the official portfolio snapshot. You can
   stage your code changes explicitly (e.g., `git add src/`), or restore the
   generated files (`git restore data/ reports/`) before committing.

## Generated Report Links

- [Executive summary](../reports/executive_summary.md)
- [Metric definitions](../reports/metric_definitions.md)
- [Data quality report](../reports/data_quality_report.md)
- [Intervention plan](../reports/intervention_plan.md)
- [Risk register](../reports/risk_register.md)

## Advanced Analytics Snapshots

Current processed snapshots include:

- `data/processed/scenario_analysis.csv`
- `data/processed/cohort_summary.csv`
- `data/processed/funnel_summary.csv`
- `data/processed/segment_funnel.csv`

