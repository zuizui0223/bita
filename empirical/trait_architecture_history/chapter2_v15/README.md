# V15 | Do less represented types use different resources?

The direct Chu question remains open. Non-WS density and substrate profiles cannot be joined across studies. Jousset et al. (2016, doi:10.1126/sciadv.1600124, Figs 2–3) report evolved morphs and resource differences, but no matching per-population frequency and isolate matrix was located. Evolved is not necessarily non-dominant.

## Independent exploratory proxy

[Padfield source](https://github.com/padpadpadpad/Padfield_2020_ISME_preadaptation_diversity_effect/tree/d66645c02e0b1b12ae9e8b7543a0070fe47a9d2f/data). V11 resource filters, clone IDs intersected with genetic_changes.csv. 42 matched clones from 12 populations. Ten recorded binary markers define profiles, not unique genomes or scored colony morphs. Counts describe a small endpoint sample, not abundance trajectories. No treatment effects pooled with Chu.

From repository root run python scripts/chapter2_v15.py with V15 workflow dependencies, then node empirical/trait_architecture_history/chapter2_v15/exact.cjs v15.json. The frozen linked.json comes from [Actions](https://github.com/zuizui0223/bita/actions/runs/50261541586), exact.json from Node 24. Arrays of two metrics always give mean pairwise 1 − Pearson r on 18 resources first, then mean absolute difference in clone mean OD. The latter is an intensity measure. T4 is the V11 reference, T5 and T6 are repeated assay readings.

## Between populations

Keep four matched clones per population (eight populations). Predictor 1 − largest observed profile count / 4 measures lack of dominance even when profiles tie. Four populations have all profiles distinct, three have 2/1/1 and one has 4 identical. Thus only three populations have a unique modal profile plus other profiles, and those three all have identical non-modal share. A strict frequency gradient is unidentified.

Center predictor within evolution regime and regress each response on it with regime intercepts. Enumerate all 4! × 4! permutations of population outcomes within regimes. Two-sided p values. Slopes below per unit fraction.

|Reading|Pattern slope|p|Intensity slope|p|
|---|---:|---:|---:|---:|
|T4|0.00506|0.639|−0.03660|0.181|
|T5|0.00738|0.431|−0.03343|0.278|
|T6|−0.00511|0.667|−0.08693|0.0139|

T4 pattern slope changes sign dropping WT-4. T6 intensity slope stays negative in every deletion, but Holm p across these six contrasts is 0.0833. No evidence here for resource partitioning. Low resolution precludes ruling it out.

## Within populations

T4 mean cross-profile (modal versus others) minus within-modal pattern distance is −0.00300, positive in one of three populations. In nine populations with variable pairwise marker distance, equal-weight mean within-population slope per discordant marker is 0.001845 (two-sided p = 0.686, 99,999 within-population clone-label shuffles preserving pair dependence). This exploratory analysis cannot establish temporal change or realized resource competition.
