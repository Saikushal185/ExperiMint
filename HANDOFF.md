# Marketing experiment evidence

Local plan commit e737fff preceded data acquisition and outcome inspection. The source documents customer-level random assignment to two creatives and a no-email control among prior-year buyers. Outcomes cover two weeks. The released file has no customer ID, inclusion weights or cost records. The analysis assumes one row per customer as documented and makes no reweighting or visit-based exclusions. The commercial policy pools the two creatives in their assigned mix. Equal-thirds SRM p=0.904 across all three original arms.

The original download failed TLS certificate validation. The maintained scikit-uplift loader supplied a compressed mirror with verified MD5 a68a81291f53a14f4e29002629803ba3. [Original documentation](https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html). [Reference loader, fetch_hillstrom and published hash](https://github.com/maks-sh/scikit-uplift/blob/master/sklift/datasets/datasets.py).

[Statsmodels proportions implementation](https://github.com/statsmodels/statsmodels/blob/main/statsmodels/stats/proportion.py) is a statistical reference, not an agent skill. The case reuses ExperiMint's two-proportion test, unpooled 95% normal difference interval and three-arm SRM check. The prespecified single comparison needs no multiplicity adjustment. The report validates all arms and binary outcomes, rejects incomplete releases and writes only aggregates. The existing Jinja autoescape selector omitted its .j2 suffix. Manual review identified and corrected it. A Windows test exposed a locale-dependent read of a UTF-8 HTML file.

## Interview walkthrough

The relevant decision is how much the campaign can afford to spend. Before opening the outcomes I committed a comparison of either assigned email against no email. Counting only visitors would condition on an outcome of assignment. I kept all 64,000 customers, checked the original three-way allocation, then estimated the conversion difference and translated the uncertainty interval into maximum spend. At $20 incremental margin and five cents per target I would launch. At $10 margin that same campaign loses money at the point estimate. The missing actual costs limit the recommendation.

## Resume

- Analyzed a randomized 64,000-customer email experiment by assigned treatment, estimating 49.5 incremental two-week conversions per 10,000 targeted with a prespecified comparison.
- Built a reproducible HTML decision report combining a 95% lift interval and margin sensitivity, estimating $0.099 break-even spend per targeted customer at an illustrative $20 contribution per conversion.


## Design and review record

The installed registry and GitHub were searched for unlsop, Unslop and Better UI. The original spelling yielded no matching repository. Unslop also refers to prose-cleaning tools and a profile generator. Better UI has upstream and vendored copies. Used the instructions directly from Damir Sokolovsky's UI-specific [Unslop skill](https://github.com/heydamir/unslop/blob/main/skills/unslop/SKILL.md) and Jakub Krehel's [Better UI skill](https://github.com/jakubkrehel/skills/blob/main/skills/better-ui/SKILL.md). Both are installable agent skills; neither required running an installer here.

Browser checks used Edge at 1366 × 950 and 390 × 844. The final captured states fit the viewport width. Tab traversal was exercised, and axe-core's text color-contrast rule reported zero violations on those states. Canvas chart labels were inspected visually; axe does not certify those labels. These checks cover the default theme. Screenshots are in reports/desktop.png and reports/mobile.png.

**CodeRabbit review pending.** Free hosted review of the unpublished diffs was authorized. Neither CodeRabbit CLI nor its VS Code extension was installed, and winget returned no package. Automatic approval review rejected the command to download the official Windows PowerShell installer for inspection with the reason “blocked by policy.” No project diff was submitted and there are no CodeRabbit findings. Local test, browser and manual findings are identified separately. [Official Windows installation and authentication](https://docs.coderabbit.ai/cli/windows).

The existing HTML template keeps lift, interval and cost threshold together. Checked the decision, assignment table and sensitivity table at both widths, keyboard reachability of the source link, and readable contrast. The generated report is static. Invalid assignments and outcomes fail before rendering. The existing synthetic report smoke test also checks escaped title text. All 29 tests passed. Manually confirmed the mirrored file's MD5 against the reference loader. The user-facing campaign CLI was rerun from an editable install.

## Verified change scope

Base commit `7a5d2c26d6feb925ed757913cb211d641b1fa36d`. Local commands exercised: `python -m experimint.cli campaign raw/hillstrom.csv.gz; python -m pytest -q --basetemp .venv/third-run; opened artifacts/reports/campaign.html`.

- `.gitignore`
- `ANALYSIS_PLAN.md`
- `HANDOFF.md`
- `README.md`
- `artifacts/reports/campaign.html`
- `reports/decision.md`
- `reports/desktop.png`
- `reports/mobile.png`
- `src/experimint/campaign.py`
- `src/experimint/cli.py`
- `src/experimint/ingest.py`
- `src/experimint/report/render.py`
- `templates/campaign.html.j2`
- `templates/report.html.j2`
- `tests/test_campaign.py`
- `tests/test_report_smoke.py`
