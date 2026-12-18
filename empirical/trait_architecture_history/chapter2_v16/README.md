# V16 | Resource breadth versus response intensity

Jousset et al. 2016 (doi:10.1126/sciadv.1600124, Methods and Fig. 3) scored 1,900 colonies but profiled only 18. No linked treatment table was located. Their evolved versus ancestral contrast differs from a frequency comparison. Xiao et al. (doi:10.5061/dryad.9cnp5hqvv) list diets from just one lake and cannot supply independent lake contrasts.

Secondary analysis of the same Padfield study as V15. Run python v16.py in this directory with numpy pandas scipy. Pinned public CSVs fetched if absent and SHA256 checked. V15 exclusions and matching. T4 reference panel of 18 substrates and sensitivity on all 31 excluding water. T5/T6 are later assay readings on the same clones. No temporal abundance data.

For each clone, calculate Shannon entropy H of relative corrected OD (negative entries set to zero for H only), exp(H), and mean signed corrected OD. Rows contain regime, population, one minus largest marker class fraction, means of those three metrics, then minimum and maximum clone mean OD. Each test reports estimates, two-sided exact p and permutation count. Omit lists slopes deleting each population.

Within three 2/1/1 populations, contrasts are singleton mean minus repeated class mean, equally weighted across populations, with all 6^3 label reallocations conditional on exchangeability. T4 H differences −.01063, −.00759 and −.00689. Mean −.00837 (p=.426), effective breadth −.116 substrates (p=.407), OD +.0241 (p=.713). Mean H contrast changes sign at T6 with either panel. Only three independent populations, with identical combined singleton shares.

Between eight four-clone samples use V15 regime intercepts and all 576 within-regime population permutations. T4 H slope −.00536 (p=.861). T6 mean OD slope +.0994 (p=.0278), minimum +.1811 (p=.0139), maximum +.0375 (p=.194). Extrema added after inspecting means. Even restricting correction to five between-population metrics at three readings on the 18-resource panel, smallest Holm p=.2083. Descriptive only. Assay intensity is not resource partitioning. No independent replication of the Chu morph-density relationship.
