# V14 | WS dominance and estimated non-WS density

[Run 50260938848](https://github.com/zuizui0223/bita/actions/runs/50260938848) reproduced both V13 checks from the SHA-pinned Chu table. Run python scripts/chapter2_v14.py from the repository root with the V14 workflow dependencies. results.json contains the numerical output from job 155019135260. The [source paper](https://doi.org/10.3389/fmicb.2021.699190) calls the fuzzy type FS. The table and output label it FZ.

Each side averages three fixed compositions (AO, OS, OV versus AS, AV, SV), each with six independent microcosms. All 36 had WS as the most frequent type. O denotes Ochrobactrum. The comparison substitutes partners at fixed richness and uses endpoint data only.

| Endpoint | With O | Without O | Difference (pointwise 95% CI) | Holm p |
|---|---:|---:|---:|---:|
| WS share | .7761 | .9183 | −.1422 [−.1896, −.0949] | — |
| WS density | 10.440 | 11.767 | −1.327 [−3.771, 1.117] | .538 |
| Other density | 2.738 | 1.094 | +1.644 [.849, 2.438] | .00107 |
| Total focal density | 13.178 | 12.861 | +.317 [−2.564, 3.197] | .819 |

Density units here are 10^8 CFU/mL. JSON uses CFU/mL. Morph estimates multiply each microcosm's total by its observed morph share. This shares sampling error with diversity. No separate direct counts validate these estimates. Welch–Satterthwaite intervals use cell mean variances and fixed equal composition weights. Holm covers the three arithmetic density contrasts within each analysis. All results are exploratory and conditional on the chosen compositions.

Smooth SM accounts for 91.5% of the estimated non-WS difference (+1.504 vs fuzzy +.140 in table units). Each single-composition omission retains a positive non-WS difference (+1.355 to +1.993), while removing AO reverses the WS point estimate. One of 18 samples without O had no observed non-WS colonies. Under log10(density + offset) the non-WS difference stays positive but unadjusted p varies (.091, .040, .0024 for offsets 1, 1000, 1000000). Zero detections need not imply extinction.

Corrected Simpson diversity equals the probability of sampling two distinct types without replacement. WS versus other pairs account for +.18482 of the +.19844 difference (93.1%). SM versus fuzzy pairs contribute +.01362. This identity describes composition and cannot allocate causal effects. Endpoint estimates support greater non-WS abundance in these communities. Neither direct facilitation nor stable coexistence follows, and a WS decrease remains possible.
