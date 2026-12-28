"""Exact two-programme conditional heterogeneity reference, not a generality claim."""
from math import comb, sqrt, exp, log, hypot, lgamma, isclose
import json
from pathlib import Path
D=Path(__file__).resolve().parents[1]/"empirical"/"trait_architecture_history"
def wilson(a,n):
    z=1.959963984540054
    p=a/n; d=1+z*z/n; c=(p+z*z/(2*n))/d
    h=z*sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return c-h,c+h
def within(q):
    a,n,b,m=q["co"]["events"],q["co"]["n"],q["mono"]["events"],q["mono"]["n"]
    p,r=a/n,b/m
    l,u=wilson(a,n); v,w=wilson(b,m)
    s=a+b; k=comb(n,a)*comb(m,b)
    ns=[comb(n,x)*comb(m,s-x) for x in range(max(0,s-m),min(n,s)+1)]
    return {"programme":q["programme"],"rd":p-r,
            "newcombe95_unpaired":[max(-1,p-r-hypot(p-l,w-r)),min(1,p-r+hypot(u-p,r-v))],
            "fisher_two_sided_unpaired":sum(x for x in ns if x<=k)/comb(n+m,s)}
def weights_for_conditioned_common_or(a,b):
    # Under a common OR the nuisance parameter cancels conditional on the
    # number of exposed successes across both programmes and each study total.
    N=[a["co"]["n"],b["co"]["n"]]; M=[a["mono"]["n"],b["mono"]["n"]]
    S=[a["co"]["events"]+a["mono"]["events"],b["co"]["events"]+b["mono"]["events"]]
    T=a["co"]["events"]+b["co"]["events"]
    xs=[]; ws=[]
    for x in range(max(0,S[0]-M[0]),min(N[0],S[0])+1):
        y=T-x
        if max(0,S[1]-M[1])<=y<=min(N[1],S[1]):
            xs.append(x)
            ws.append(comb(N[0],x)*comb(M[0],S[0]-x)*comb(N[1],y)*comb(M[1],S[1]-y))
    return xs,ws
def lower_limit(xs,ws,obs,alpha=.025):
    def upper(logtheta):
        a=[log(w)+x*logtheta for x,w in zip(xs,ws)]
        m=max(a); v=[exp(t-m) for t in a]
        return sum(t for x,t in zip(xs,v) if x>=obs)/sum(v)
    lo,hi=-30.,30.
    for _ in range(100):
        mid=(lo+hi)/2
        if upper(mid)<alpha: lo=mid
        else: hi=mid
    return exp((lo+hi)/2)
def check():
    s=json.loads((D/"chapter2_coculture_endpoint_v4_input.json").read_text())
    r=json.loads((D/"chapter2_coculture_endpoint_v4_readout.json").read_text())
    a,b=s["programmes"]
    # Source-check the parent receipt instead of trusting manually copied counts.
    old=json.loads((D/a["receipt"]).read_text())["source_evolution"]
    assert (a["co"]["events"],a["co"]["n"],a["mono"]["events"],a["mono"]["n"])==(old["Pputida_coculture_bimodal_lines_at_endpoint"],old["Pputida_coculture_founding_lines"],old["Pputida_monoculture_bimodal_lines_at_endpoint"],old["Pputida_monoculture_founding_lines"])
    assert (b["co"]["events"],b["co"]["n"],b["mono"]["events"],b["mono"]["n"])==(0,5,5,5)
    assert len({a["programme"],b["programme"]})==2
    assert not b["other_focal_species"]["included_as_independent_programme"]
    for q,expected in zip(s["programmes"],r["within"]):
        w=within(q)
        assert w["programme"]==expected["programme"]
        for k in ["rd","fisher_two_sided_unpaired"]: assert isclose(w[k],expected[k],abs_tol=1e-12)
        assert all(isclose(x,y,abs_tol=1e-12) for x,y in zip(w["newcombe95_unpaired"],expected["newcombe95_unpaired"]))
    xs,ws=weights_for_conditioned_common_or(a,b); obs=a["co"]["events"]
    h=r["heterogeneity"]
    assert xs==h["support_altameemi_co_events"] and ws==h["weights"]
    assert sum(ws)==h["total_weight"]
    observed=ws[xs.index(obs)]
    assert isclose(sum(w for w in ws if w<=observed)/sum(ws),h["probability_ordered_exact_p"],abs_tol=1e-12)
    assert isclose(lower_limit(xs,ws,obs),h["exact_conditional_central95_lower_ratio_of_odds_ratios"],rel_tol=1e-10)
    assert isclose(2*0.5**4,r["altameemi_paired_two_sided_sign_p"])
    J=exp(lgamma(5)-.5*log(5)-lgamma(4.5))
    assert isclose(sqrt(10.026/3)*J,r["soil_specialization"]["g_exact_J"],rel_tol=1e-10)
    assert not r["meta_pool"]["common_pooled_effect_reported"]
    assert not r["meta_pool"]["moderator_identified"]
    print(json.dumps(r,indent=2))
if __name__=="__main__":
    check()
