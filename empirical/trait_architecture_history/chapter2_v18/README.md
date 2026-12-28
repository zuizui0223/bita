# V18 | Opposing shifts from a common ancestor

Question: does an increase in minority frequency accompany opposing changes in resource profiles? Only an endpoint prediction is testable here. The Padfield populations are independent of Ara−2, reused from V15–16. No added replicate time series. Run python v18.py with numpy, pandas and scipy. Two pinned author CSVs are fetched and verified by SHA256. No genomic inference beyond matching published marker profiles.

## Design

The reference is the mean of five samples from one ancestral stock. Normalize nonnegative corrected OD within clone over the V11 18 resources, subtract the reference, and take the **negative cosine** between the resulting vectors. Positive means an obtuse angle. Auxiliary metrics are fraction of substrates with strictly opposite shifts and fraction of pairs with obtuse angles. This order applies to every three-element metric array. Signs alone can be sensitive to small changes. T4 is the reference. T5–6 are later assay readings of the same clones.

12 populations, 42 matched evolved clones. For each population take the mean across all sampled pairs, including within-profile pairs. Restrict the gradient to eight populations with four clones. Regress on one minus the largest observed marker share with regime intercepts. Enumerate all 576 population permutations within regimes, two sided. Four samples have four distinct profiles and one has only one profile. This index includes ties and cannot identify a minority trajectory. Ancestral profiles are not repeated baseline population counts.

Only WT-B5, WT-1 and WT-2 have a unique most frequent profile plus other profiles (2/1/1). Compare each singleton to both members of the repeated profile. Average within each population first. Enumerate all 216 assignments of two repeated labels per population for upper-tail tests. Every population has 50% total singletons. These marker groups are proxies for lineages. The same share precludes estimating a slope for this strict subset.

## Findings

Mean cross-class cosines (ordinary sign) +.440, +.744, +.878. Zero of 12 cross-class pairs have obtuse angles, while 23.1% of substrate comparisons show opposite signs. The latter is not enriched (upper p=.778). The eight-population negative-cosine slope +.116 (p=.736) changes sign excluding WT-B2 and at T6. All 31 substrates excluding water give +.100 (p=.806). Signed unnormalized OD gives −.052 (p=.875). An exploratory T6 raw sign slope is negative (p=.014 unadjusted), with no corresponding normalized evidence. Sensitivities are not independent tests of replication.

Background analysis subtracts the equal-weight mean of other populations in the same regime, removing common response and shared reference error. Mean cross-class cosine +.249, gradient +.008 (p=.958). The observed directional similarity does not establish identical niches. No direct inference on within-population frequency changes.

## Further sources screened

Friesen et al. 2004 (PMID 15068343) report five dimorphic populations. Herron and Doebeli 2013 (doi:10.1371/journal.pbio.1001490) report allele trajectories for three populations. We could not verify repeated matched lineage-specific resource measurements and frequencies across these populations. Do not count these publications as additional tests or assume independent population IDs.
