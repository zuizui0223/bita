# V17 | Lower-tail responses in Ara−2

Independent of Padfield and Chu. All observations here belong to ONE evolutionary population. The two data sources measure different attributes of this population. They do not increase the independent population count.

## Viable counts

Run python v17.py (pandas, numpy, scipy). Pinned author sources in urls. Good et al. m2 haplotype timecourse first three rows supply generation and two inferred clade frequencies. Use the smaller share conditional on the two clades. No assignment of minor status to S or L. Ascensao et al. experiments.csv maps 14 sampled clones across seven generations to L and S. Average paired technical counts when available, scale by recorded dilution and 1e6 for a relative count index, then average four days and two repeats equally. 112 clone-repeat-day rows. Different clones represent the same lineage through time. Viable counts can reflect cell size and viability as well as resource use.

Spearman correlations of adjacent changes are descriptive. Six unequal, overlapping intervals cannot be treated as independent replicates. L starts lower. Lower count tracks minority share (rho .771), as does upper (.886). Gap rho −.600. Two rises in minority share. At 10–15k the gap grows, at 20–30k it shrinks. The single E6 batch gives lower rho .900. Smoothing minority share over three or five consecutive observations centered on each generation (shortened at endpoints) reduces lower rho to .029 and .143. This sensitivity limits interpretation of the exact-generation signal.

## Independent resource assays within the same population

Großkopf et al. 2016, doi:10.1186/s12862-016-0733-x, Fig S3, Figshare 4416347. Run python source.py then python curves.py with PyMuPDF, requests and Pillow in addition to the dependencies above. Recover approximate optical density from published curves. No raw well readings available here. Do not assume clone identity between studies. Match by generation alone. S and L annotations come from the panels, not from frequency ranks.

Average the digitized 24-hour curve, or the final hour for sensitivity. Use squared color excess weights across each vertical slice or the strongest pixel. Metrics are in the same format as viable counts. Checks give change correlations after smoothing frequency over three observations and after dividing both changes by elapsed generations respectively. No inference about individual cells, consumption flux or evolutionary causality.

On glucose, change in S (initially lower) tracks change in minority share (+.714), while L goes the other way (−.771). The lower envelope declines in two of three intervals with rising minority share. Its change correlation is −.543 (smoothed −.600). The absolute gap increases with minority share (+.771), sensitive to smoothing (+.029). On acetate the lower envelope gives −.371, reversing with smoothing (+.600). Neither supports consistent improvement of the weaker type. The same minority index can rise through changes in either lineage. No longitudinal association is evidence of a direct effect of frequency.
