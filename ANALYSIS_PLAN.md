# Hillstrom email experiment · plan before outcome inspection

Population: all 64,000 customers in the released test who purchased in the prior twelve months. One row per randomized customer. Compare assignment to either email creative (pooled as a mixed-creative campaign) against assignment to no email. Keep non-visitors and non-buyers. Primary outcome is binary purchase conversion during the following two weeks. Analyze all rows unweighted: original documentation describes the randomized test file, gives no subsampling probabilities or weights. No inference to customers absent from that file.

Use the existing two-proportion function's unpooled two-sided 95% normal interval for the absolute difference. Report relative lift against the control rate and additional conversions per 10,000. Check the documented equal three-way allocation before pooling, with the existing 0.001 SRM threshold. No subgroup tests or sequential looks.

Illustrative cost $0.05 per targeted customer and $20 contribution per incremental conversion imply minimum commercially meaningful lift of 0.25 percentage points. Sensitivity at $10, $20, $50 margin and the lower, observed, upper lift. Launch only if even the lower bound exceeds break-even and SRM passes; stop if the upper bound is below break-even; otherwise collect more data. Costs exclude fixed creative cost unless included separately.

[Original assignment, sampling frame and observation window](https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html).
