"""Stage 2b: analyses. Inputs: data/*.csv. Outputs: data/*.csv + data/results.json.
Scores in the MCDM layers are STRUCTURED ANALYST JUDGEMENT tied to evidence-card IDs (not econometric estimates)."""
import json, pathlib, numpy as np, pandas as pd
R = pathlib.Path(__file__).resolve().parent.parent; D = R/"data"
rng = np.random.default_rng(1405)  # fixed seed: reproducible
out = {}

# ---------- 1. concentration (shares, HHI lower bound from published top-N) ----------
fl = pd.read_csv(D/"iran_partner_flows.csv"); conc=[]
for s,g in fl.groupby("series"):
    tot = g.loc[g.partner=="ALL","value_usd_bn"].iloc[0]; p = g[g.partner!="ALL"].copy()
    p["share"] = p.value_usd_bn/tot
    conc.append(dict(series=s,total_usd_bn=tot,top1=p.sort_values("share").iloc[-1].partner,top1_share=p.share.max(),
                     topN_share=p.share.sum(),n=len(p),hhi_lower_bound=float((p.share**2).sum()*10000),
                     china_share=float(p.loc[p.partner=="China","share"].sum())))
conc = pd.DataFrame(conc); conc.to_csv(D/"concentration.csv",index=False); out["concentration"]=conc.round(3).to_dict("records")

# ---------- 1b. illustrative effective China share (direct + theta x UAE-route share); theta is an UNKNOWN (data gap), so we show a range ----------
eff=[]
for theta in (0.0,0.2,0.35,0.5):
    eff.append(dict(basis="IRICA_SY1403",theta_china_origin_in_UAE_route=theta,direct_china_share_pct=26.7,uae_share_pct=30.4,effective_china_share_pct=26.7+theta*30.4))
pd.DataFrame(eff).to_csv(D/"effective_china_share.csv",index=False)

# ---------- 2. complementarity (Michaely) and similarity (Finger-Kreinin) ----------
pe = pd.read_csv(D/"partner_exports_chapter.csv"); ib = pd.read_csv(D/"iran_baskets_chapter.csv")
set_ = ib.hs.astype(str).str.zfill(2).tolist(); ib["hs"]=ib.hs.astype(str).str.zfill(2); pe["hs"]=pe.hs.astype(str).str.zfill(2)
def michaely(vec):
    m = ib.set_index("hs")[vec].reindex(set_).fillna(0); m=m/m.sum(); res={}
    for p,g in pe.groupby("partner"):
        x=g.set_index("hs").export_usd_bn.reindex(set_); x=x/x.sum(); res[p]=1-0.5*float((m-x).abs().sum())
    return res
comp = pd.DataFrame({"michaely_tdm":michaely("iran_import_share_tdm_pct"),"michaely_baci_top10":michaely("iran_import_share_baci_pct")})
sI = ib.set_index("hs").iran_export_share_pct.reindex(set_).fillna(0)/100
fk={}
for p,g in pe.groupby("partner"):
    sp = g.set_index("hs").export_usd_bn.reindex(set_)/g.partner_total_usd_bn.iloc[0]
    fk[p]=float(np.minimum(sI,sp).sum())
comp["finger_kreinin_lower_bound"]=pd.Series(fk)
comp.to_csv(D/"complementarity.csv",encoding="utf-8-sig"); out["complementarity"]=comp.round(3).to_dict("index")

# ---------- 3. supply-fit by industry x partner (scale of partner exports vs Iran import demand) ----------
IMP_TOTAL_TDM = 68.55
dem = (ib.set_index("hs").iran_import_share_tdm_pct/100*IMP_TOTAL_TDM)
ind_chap = {"food_agri":["08","10","12","15","23"],"pharma_medical":["30","90"],"parts_equipment":["85","73","40"],"machinery":["84"],
 "energy_power":["85","84"],"petrochem_chem":["29","38","39","31","28"],"steel_metals":["72","73","76"],"transport_logistics":["87","86","89"],
 "industrial_it":["90","85"]}
fit=[]
for ind,chs in ind_chap.items():
    for p,g in pe.groupby("partner"):
        gx=g.set_index("hs").export_usd_bn
        lr=[np.log10(gx[c]/dem[c]) for c in chs if c in dem.index and pd.notna(dem.get(c)) and dem[c]>0]
        med = float(np.median(lr)) if lr else np.nan
        score = 1 if med<0 else 2 if med<1 else 3 if med<2 else 4 if med<3 else 5
        fit.append(dict(industry=ind,partner=p,median_log10_ratio=med,n_chapters_used=len(lr),supply_fit_1to5=score if lr else np.nan))
fit=pd.DataFrame(fit); fit.to_csv(D/"supply_fit.csv",index=False); 

# ---------- 4. Layer A: industry priority (proposal Table 4 weights) ----------
crit = ["strategic","network","damage","revival","tech","employment","import_dep","cost_eff","institutional","rent_risk_rev"]
W = np.array([15,15,10,10,10,10,10,10,5,5])/100
A = { # scores 1-5; rent_risk_rev: 5 = low rent/lock-in risk
"food_agri":[5,4,3,4,2,5,4,4,3,3],"pharma_medical":[5,3,3,3,4,3,4,3,3,4],"parts_equipment":[4,5,4,3,4,4,5,3,3,3],
"machinery":[4,4,3,3,4,4,5,3,3,3],"energy_power":[5,5,5,3,3,3,3,3,2,3],"petrochem_chem":[4,4,5,3,3,3,2,4,3,2],
"steel_metals":[4,4,5,3,3,4,2,4,3,2],"transport_logistics":[5,5,4,3,3,3,3,3,3,3],"industrial_it":[4,4,2,4,5,2,4,4,3,4],
"dual_use":[5,3,3,2,4,2,4,2,1,2]}
inds=list(A); M=np.array([A[i] for i in inds],float)
def wsum(M,w): return M@w
def topsis(M,w):
    V=M/np.sqrt((M**2).sum(0))*w; ideal=V.max(0); anti=V.min(0)
    dp=np.sqrt(((V-ideal)**2).sum(1)); dm=np.sqrt(((V-anti)**2).sum(1)); return dm/(dp+dm)
ws=wsum(M,W); tp=topsis(M,W)
# Table 5 filters: dual_use fails 'intervention space' and 'participation'; industrial_it deferred on 'minimum data'
filt={i:"pass" for i in inds}; filt["dual_use"]="fail: خارج از فضای مداخله/امکان مشارکت (تحلیل کلان‌سطح، بدون جزئیات فنی)"; filt["industrial_it"]="pass-conditional: حداقل داده"
lay=pd.DataFrame(M,index=inds,columns=crit); lay["weighted_sum"]=ws; lay["topsis"]=tp
lay["rank_ws"]=lay.weighted_sum.rank(ascending=False,method="min").astype(int); lay["rank_topsis"]=lay.topsis.rank(ascending=False,method="min").astype(int)
lay["table5_filter"]=pd.Series(filt); lay.to_csv(D/"industry_priority.csv",encoding="utf-8-sig")
# Monte Carlo: weights ~ Dirichlet(30*W); scores perturbed +/-1 with p=0.20 (data-quality noise), 5000 draws; filtered industries stay in the pool
N=5000; ranks=np.zeros((N,len(inds)),int)
for n in range(N):
    w=rng.dirichlet(30*W); Mn=M.copy(); mask=rng.random(M.shape)<0.20
    Mn[mask]=np.clip(Mn[mask]+rng.choice([-1,1],mask.sum()),1,5)
    s=wsum(Mn,w); ranks[n]=(-s).argsort().argsort()+1
mc=pd.DataFrame({"industry":inds,"mean_rank":ranks.mean(0),"p05":np.percentile(ranks,5,axis=0),"p95":np.percentile(ranks,95,axis=0),
 "p_top6":(ranks<=6).mean(0),"p_top3":(ranks<=3).mean(0)}).sort_values("mean_rank"); mc.to_csv(D/"industry_rank_stability.csv",index=False,encoding="utf-8-sig")
# OAT: +/-50% on each criterion weight (renormalised): count rank changes of top-6 set
base_top=set(np.array(inds)[np.argsort(-ws)[:6]]); oat=[]
for j,c in enumerate(crit):
    for f in (0.5,1.5):
        w=W.copy(); w[j]*=f; w/=w.sum(); top=set(np.array(inds)[np.argsort(-wsum(M,w))[:6]]); oat.append(dict(criterion=c,factor=f,top6_changed=len(base_top-top)))
pd.DataFrame(oat).to_csv(D/"industry_oat.csv",index=False)
out["industry"]={"rank_ws":lay.rank_ws.to_dict(),"top6_base":sorted(base_top),"mc_top6_prob":mc.set_index("industry").p_top6.round(3).to_dict(),
 "oat_max_change":int(pd.DataFrame(oat).top6_changed.max()),"spearman_ws_vs_topsis":float(pd.Series(ws).corr(pd.Series(tp),method="spearman"))}

# ---------- 5. Layer B: partner fit (geoeconomic criteria) ----------
PW=dict(supply_fit=.30,payment_sanction=.25,tech_transfer=.15,leverage_rev=.15,logistics=.15)
base={ # partner-level scores 1-5 (judgement; evidence in rationale_B.csv)
"China":dict(payment_sanction=3,tech_transfer=2,leverage_rev=2,logistics=3),
"Russia":dict(payment_sanction=4,tech_transfer=3,leverage_rev=3,logistics=3),
"Spain":dict(payment_sanction=1,tech_transfer=4,leverage_rev=4,logistics=2),
"Oman":dict(payment_sanction=4,tech_transfer=1,leverage_rev=5,logistics=4)}
over={("energy_power","Russia"):dict(tech_transfer=4),("energy_power","China"):dict(tech_transfer=3),("energy_power","Spain"):dict(tech_transfer=5),
 ("industrial_it","China"):dict(tech_transfer=1),("pharma_medical","Spain"):dict(payment_sanction=2),("food_agri","Spain"):dict(payment_sanction=2),
 ("food_agri","Russia"):dict(tech_transfer=2),("steel_metals","Oman"):dict(tech_transfer=2),("transport_logistics","Oman"):dict(tech_transfer=2,logistics=5),
 ("transport_logistics","Russia"):dict(logistics=4),("machinery","China"):dict(tech_transfer=3)}
rows=[]
for _,r in fit.iterrows():
    s=dict(base[r.partner]); s.update(over.get((r.industry,r.partner),{})); s["supply_fit"]=r.supply_fit_1to5
    sc=sum(PW[k]*s[k] for k in PW) if pd.notna(s["supply_fit"]) else np.nan
    rows.append(dict(industry=r.industry,partner=r.partner,**s,partner_fit=sc))
pf=pd.DataFrame(rows); pf.to_csv(D/"partner_fit.csv",index=False,encoding="utf-8-sig")
# role gate: a partner is an eligible SOURCE only if supply_fit>=2 (can plausibly supply the chain); otherwise it can only be a CHANNEL/hub.
pf["eligible_source"]=pf.supply_fit>=2
pf.to_csv(D/"partner_fit.csv",index=False,encoding="utf-8-sig")
chan=pf.groupby("partner").apply(lambda g:(g.payment_sanction+g.logistics).mean()).sort_values(ascending=False)
lead=[]
for ind in pf.industry.unique():
    g=pf[(pf.industry==ind)&pf.eligible_source].set_index("partner"); X=g[list(PW)].values.astype(float); cnt=pd.Series(0,index=g.index)
    for _ in range(3000):
        w=rng.dirichlet(20*np.array(list(PW.values()))); cnt[g.index[(X@w).argmax()]]+=1
    d=dict(industry=ind,**{p:cnt.get(p,0)/3000 for p in ["China","Russia","Spain","Oman"]}); d["top_source"]=cnt.idxmax(); d["n_eligible"]=len(g); lead.append(d)
pd.DataFrame(lead).to_csv(D/"partner_lead_prob.csv",index=False,encoding="utf-8-sig")
out["partner_fit_top"]={r["industry"]:r["top_source"] for r in lead}; out["channel_ranking"]=chan.round(2).to_dict()

# ---------- 6. scenario simulation: 3 strategies x 3 world states (illustrative priors, NOT forecasts) ----------
srcs=["China","Russia","Spain","Oman","Others","Domestic"]
mix={"S1_china_concentration":[.70,.05,.00,.10,.05,.10],"S2_partner_diversification":[.40,.15,.08,.12,.15,.10],"S3_domestic_capacity":[.35,.10,.05,.10,.10,.30]}
cost={"China":0,"Russia":.05,"Spain":.15,"Oman":.20,"Others":.08,"Domestic":.15}
state_p={"A_durable_ceasefire_relief":[.08,.15,.15,.05,.10,.08],"B_prolonged_coercive_bargaining":[.20,.25,.40,.15,.30,.15],"C_escalation":[.40,.35,.60,.30,.50,.35]}
sev_ab=(2,3)  # Beta(2,3) mean 0.4 severity of a supply interruption (fraction of that source's volume lost in the year)
res=[]
for sn,x in mix.items():
    x=np.array(x); prem=float(sum(xx*cost[s] for xx,s in zip(x,srcs))); hhi=float((x**2).sum()*10000)
    for st,pp in state_p.items():
        pp=np.array(pp); K=20000
        hit=rng.random((K,6))<pp; sev=rng.beta(*sev_ab,(K,6)); loss=(x*hit*sev).sum(1)
        res.append(dict(strategy=sn,world_state=st,mean_shortfall=loss.mean(),p95_shortfall=np.percentile(loss,95),p_loss_gt20pct=(loss>.2).mean(),hhi=hhi,cost_premium=prem))
sc=pd.DataFrame(res); sc.to_csv(D/"scenario_simulation.csv",index=False); out["scenario"]=sc.round(3).to_dict("records")
# 6b. sensitivity of the strategy ranking to China's disruption probability in world state B (others held at state-B priors)
sens=[]
for pc in [.05,.10,.15,.20,.30,.40,.50,.60]:
    pp=np.array(state_p["B_prolonged_coercive_bargaining"]); pp[0]=pc
    for sn,x in mix.items():
        x=np.array(x); K=20000; hit=rng.random((K,6))<pp; sev=rng.beta(*sev_ab,(K,6)); loss=(x*hit*sev).sum(1)
        sens.append(dict(china_p=pc,strategy=sn,mean_shortfall=loss.mean(),p95_shortfall=np.percentile(loss,95)))
sens=pd.DataFrame(sens); sens.to_csv(D/"scenario_sensitivity.csv",index=False)
pv=sens.pivot(index="china_p",columns="strategy",values="mean_shortfall"); be=pv[pv["S2_partner_diversification"]<pv["S1_china_concentration"]]
out["breakeven_mean_china_p"]=float(be.index.min()) if len(be) else None
pv95=sens.pivot(index="china_p",columns="strategy",values="p95_shortfall"); be95=pv95[pv95["S2_partner_diversification"]<pv95["S1_china_concentration"]]
out["breakeven_p95_china_p"]=float(be95.index.min()) if len(be95) else None
# 6c. correlated disruptions: Gaussian one-factor copula over the six sources (rho = common-shock loading); marginals stay at the state priors.
from scipy.stats import norm
corr=[]
for st in ["B_prolonged_coercive_bargaining","C_escalation"]:
    pp=np.array(state_p[st]); thr=norm.ppf(pp)
    for rho in [0.0,0.3,0.6]:
        K=20000; f=rng.standard_normal((K,1)); e=rng.standard_normal((K,6)); z=np.sqrt(rho)*f+np.sqrt(1-rho)*e
        hit=z<thr; sev=rng.beta(*sev_ab,(K,6))
        for sn,x in mix.items():
            x=np.array(x); loss=(x*hit*sev).sum(1)
            corr.append(dict(world_state=st,rho=rho,strategy=sn,mean_shortfall=loss.mean(),p95_shortfall=np.percentile(loss,95),p_loss_gt20pct=(loss>.2).mean()))
corr=pd.DataFrame(corr); corr.to_csv(D/"scenario_correlation.csv",index=False); out["scenario_correlation"]=corr.round(3).to_dict("records")
# 6d. valuation break-even: total cost = cost_premium + lam * shortfall-measure; lam = value placed on one point of shortfall relative to one point of price premium.
# On the MEAN measure the alternatives never beat S1 in state B (their mean shortfall is higher) -> reported as None; on the TAIL (p95) measure a finite lam exists.
vb=[]
for st in ["B_prolonged_coercive_bargaining","C_escalation"]:
    base=sc[sc.world_state==st].set_index("strategy")
    for meas in ["mean_shortfall","p95_shortfall"]:
        for alt in ["S2_partner_diversification","S3_domestic_capacity"]:
            dp=base.loc[alt,"cost_premium"]-base.loc["S1_china_concentration","cost_premium"]
            ds=base.loc["S1_china_concentration",meas]-base.loc[alt,meas]
            vb.append(dict(world_state=st,measure=meas,alternative=alt,lambda_breakeven=(float(dp/ds) if ds>0 else None)))
pd.DataFrame(vb).to_csv(D/"valuation_breakeven.csv",index=False); out["valuation_breakeven"]=vb
json.dump(out,open(D/"results.json","w"),ensure_ascii=False,indent=1,default=float)
print("analysis done")
