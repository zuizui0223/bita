# V13 | Morphotype diversity at fixed competitor richness

Among the six two-partner communities, all three means with Ochrobactrum (O) exceed all three without it. The corrected Gini–Simpson means are AO .4632, OS .2962, OV .2804, AV .2294, SV .1122 and AS .1029. A, S and V denote Achromobacter, Stenotrophomonas and Variovorax. The focal species is present in every cell. See [Chu et al.](https://doi.org/10.3389/fmicb.2021.699190).

## Within richness levels

The contrast averages the fixed combinations containing a named partner and subtracts the average of the remaining combinations at the same richness. It measures substitution within this panel. It cannot isolate a partner added while holding everything else constant.

| Competitors | O contrast | Pointwise 95% CI | Holm p across 12 |
|---|---:|---:|---:|
| 1 | −.00433 | −.13546 to .12680 | 1 |
| 2 | +.19844 | .13795 to .25892 | .00000315 |
| 3 | +.12943 | −.07793 to .33679 | 1 |

Removing each two-partner composition in turn gives O contrasts from .14013 to .23905. Removing AO gives .14013 [.06832, .21193]. The S contrast at richness two is −.15393 (adjusted p=.00017). The four substitution contrasts within a richness level sum to zero. They share the same observations.

Testing for change directly gives O two minus one +.20277 (Holm p=.0608 across eight contrasts) and two minus three +.06901 (adjusted p=1). A peak at two remains uncertain.

## Is the result unique to AO?

Each pair of two-partner communities below uses each competitor exactly once. Comparing these averages cancels additive identity terms at fixed richness. (AO + SV)/2 exceeds (AS + OV)/2 by .09602 (Holm p=.0281 across three partitions), but differs from (AV + OS)/2 by only .02493 (adjusted p=.508). These contrasts cannot attribute the difference uniquely to AO.

Across the full factorial design the mean AO difference of differences is +.14653 [.05544, .23762] (Holm p=.01315 across six pairs). This comparison spans richness levels. The original paper already reports an AO interaction. The four background estimates are .28511 (neither S nor V), .21269 (S), .06710 (V), .02121 (both). Omitting the first background gives .10034 [−.01241, .21309]. The V moderation contrast is −.20474 (Holm p=.0568 across two moderators). Treat this pattern as hypothesis generating.

## Reproduction and limits

Run `python contrasts.py > results.json` with SciPy. The script verifies the sibling V12 input blob and reconstructs 16 independent cell means and their mean variances from the V8 output, undoing the 1/225 variance weighting on 15 non-control cells. Each cell represents six microcosms. Empty string denotes the focal monoculture. Each contrast uses the sum of squared weights times cell mean variances and Welch–Satterthwaite t inference with five residual degrees of freedom per cell. Weights are included. Intervals are unadjusted. Holm adjustments apply separately within each stated family. Background and deletion analyses are descriptive. All analyses are post hoc, conditional on these fixed communities. No new independent study, causal mechanism or functional specialization is established.
