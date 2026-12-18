# V12 | Does the morphology contrast depend on partner number?

Using the same corrected endpoint Simpson index, the estimated Chu effect shrinks when both studies expose the focal population to a single partner. Partner identity, time, scoring resolution and sampling still differ. This is an exploratory design sensitivity with two independent studies.

| Chu partner set | Difference vs monoculture (95% CI) | Relative change | p against Howells, difference scale | p against Howells, log ratio scale |
|---|---|---:|---:|---:|
| All 15 compositions | 0.11177 (0.05022, 0.17331) | +80.63% | .1314 | .0228 |
| Four single partners | 0.06477 (-0.00906, 0.13859) | +46.72% | .4390 | .1551 |
| Eleven multiple partners | 0.12886 (0.06672, 0.19100) | +92.96% | .0850 | .0136 |

Howells has one partner and a +0.01615 difference (+3.31%). The small Chu control mean (0.13862 vs 0.48734 in Howells) amplifies proportional differences. V11's normal log-ratio Q p=.00578 reproduces under normal_p. The table uses Satterthwaite t references. V8's additive and V11's proportional tests address distinct hypotheses.

## Within Chu

Multiple minus single gives +0.06409 (0.00462, 0.12357), p=.0357. Two minus one gives +0.04401, p=.1484. Omitting POA gives +0.04452, p=.1421. Seven of eleven single-composition omissions retain p<.05. These are overlapping sensitivity checks. The evidence for a general partner-number effect is fragile.

The multiple-minus-single contrast varies with the presence of Achromobacter (+.17026 present vs +.00125 absent) and Ochrobactrum (+.13054 vs -.04758). Interaction p values adjusted by Holm across A/O/S/V are .0152/.0487/.0835/.1508. Presence strata compare seven multispecies combinations against one single partner, absence strata compare four against three. This conflates composition and richness distributions and cannot isolate a causal interaction. The source already reports an A by O interaction (https://doi.org/10.3389/fmicb.2021.699190). These exploratory tests are distinct and use the same observations.

## Targeted study screening

Eligibility requires endpoint within-focal morphotype frequencies or comparable corrected Simpson estimates with population-level uncertainty and a monoculture reference. Do not encode nonsignificance as zero.

* Tan et al. 2016 (https://doi.org/10.1098/rspb.2016.0241), results and Table 1. Three of six competing taxa reduced phenotypic richness in reported comparisons. Retain as richness evidence. Richness alone cannot recover frequencies.
* Zhang et al. 2012 (https://doi.org/10.1111/j.1558-5646.2011.01559.x). Separate early acceleration in homogeneous conditions from unresolved endpoint effects. Workbook https://doi.org/10.5061/dryad.577t4d00 pending counts and variance verification.
* Jousset et al. (https://pmc.ncbi.nlm.nih.gov/articles/PMC4928988/), Fig. 2. Fraction of evolved phenotypes measures replacement. No conversion to multitype Simpson.
* Padfield retains its separate functional outcome. No additional common endpoint was verified in this targeted screen.

## Reproduction

Run python audit.py from this directory with SciPy. input.json contains the unbiased Chu and Howells endpoint objects extracted from [V8 job](https://github.com/zuizui0223/bita/actions/runs/48484401621/job/148939595488). No original data were re-downloaded. V8 chu_fixed lists cells in sorted order after the shared control variance. Multiply each weighted variance contribution by 225 to recover the independent cell mean variance. Reweight each fixed subset equally and count the shared control once or cancel it in within-Chu differences. Use independent group variance components, first-order delta variance for log ratios and Welch–Satterthwaite degrees of freedom. effect_CI95 stores estimate, lower, upper. Unadjusted exploratory p values except holm_four. No population of partner species is sampled at random.
