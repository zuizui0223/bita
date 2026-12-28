"""Reproduce summary-statistic V5; does not download or pool any outcomes."""
import json, math
from pathlib import Path
D=Path(__file__).resolve().parents[1]/"empirical"/"trait_architecture_history"
def exact(matched):
    w=[math.comb(4,x)**(1 if matched else 2)*math.comb(5,4-x)**2 for x in range(5)]
    z=sum(w); lo,hi=-20.,20.
    for _ in range(100):
        m=(lo+hi)/2
        p=w[-1]*math.exp(4*m)/sum(a*math.exp(i*m) for i,a in enumerate(w))
        if p<.025: lo=m
        else: hi=m
    return w,z,sum(a for a in w if a<=w[-1])/z,2*w[-1]/z,math.exp((lo+hi)/2)
def close(a,b):
    assert math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-12),(a,b)
def verify():
    x=json.loads((D/"chapter2_niche_identity_v5_input.json").read_text())
    y=json.loads((D/"chapter2_niche_identity_v5_readout.json").read_text())
    q=x["sources"]["chu"]; t=y["chu"]
    assert q["n"]==q["combination_n"]*q["replicates_per_combination"]==96
    fr=q["unadjusted_richness"]["F"]; seq=q["sequential_O_then_richness"]
    fo,fa,df=seq["F_O"],seq["F_richness_after_O"],seq["df2"]
    r=fr/(fr+q["unadjusted_richness"]["df2"]); o=fo/(df+fo+fa); j=(fo+fa)/(df+fo+fa)
    for k,v in {"R2_richness_only":r,"R2_O_only":o,"R2_joint":j,"unique_richness_delta_R2":j-o,"unique_O_delta_R2":j-r,"shared_R2":r+o-j,"reverse_order_O_F_1_93":(j-r)/(1-j)*df,"richness_after_O_partial_R2":fa/(df+fa),"O_by_A_partial_R2":q["O_by_A_interaction"]["F"]/(q["O_by_A_interaction"]["F"]+q["O_by_A_interaction"]["df2"]),"any_competitor_presence_partial_R2":q["any_competitor_presence"]["F"]/(q["any_competitor_presence"]["F"]+94),"WS_fraction_richness_partial_R2":q["WS_fraction_richness"]["F"]/(q["WS_fraction_richness"]["F"]+94),"WS_fraction_richness_after_O_partial_R2":q["WS_fraction_O_then_richness"]["F_richness_after_O"]/(q["WS_fraction_O_then_richness"]["F_richness_after_O"]+93)}.items(): close(v,t[k])
    # For F(1,93), the F survival function can be checked using scipy if installed.
    try:
        from scipy.stats import f
    except ImportError: pass
    else: close(f.sf(t["reverse_order_O_F_1_93"],1,93),t["reverse_order_O_p"])
    a=x["sources"]["altameemi"]; old=json.loads((D/a["source_receipt"]).read_text())["source_evolution"]
    assert (a["co"]["events"],a["co"]["n"],a["mono"]["events"],a["mono"]["n"])==(old["Pputida_coculture_bimodal_lines_at_endpoint"],old["Pputida_coculture_founding_lines"],old["Pputida_monoculture_bimodal_lines_at_endpoint"],old["Pputida_monoculture_founding_lines"])
    for key,matched in [("unpaired",False),("matched",True)]:
        w,z,p,p2,l=exact(matched); h=y["paired_sensitivity"][key]
        assert (w,z)==(h["weights"],h["sum"])
        for v,k in [(p,"probability_ordered_exact_p"),(p2,"doubled_upper_tail_p"),(l,"lower_central95_ratio_of_conditional_odds_ratios")]:close(v,h[k])
    h=x["sources"]["howells"]
    assert h["pfluorescens"]["mono"]=={"events":4,"n":4}
    assert h["pfluorescens"]["co"]=={"events":5,"n":5}
    assert h["pfluorescens"]["same_coculture_microcosms"]
    close(2/2**h["ecoli"]["co"]["n"],y["howells"]["within_same_coculture_paired_species_outcome_exact_two_sided_sign_p"])
    b=x["sources"]["bailey"]
    for name,key in [("fitness","fitness_partial_R2"),("fitness_by_diversification","fitness_by_diversification_partial_R2"),("competitor_diversity_by_type","competitor_diversity_by_type_partial_R2")]:
        f=b[name]["F"]; close(f/(f+b[name]["df2"]),y["bailey"][key])
    assert not y["cross_study_pool_performed"] and not y["meta_regression_performed"]
    print(json.dumps(y,indent=2))
if __name__=="__main__": verify()
