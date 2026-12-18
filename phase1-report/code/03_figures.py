"""Stage 2c: Persian figures (Vazirmatn; native RTL layout in matplotlib 3.11)."""
import pathlib, json, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
R=pathlib.Path(__file__).resolve().parent.parent; D=R/"data"; F=R/"figures"; F.mkdir(exist_ok=True)
for f in ["Vazirmatn-Regular.ttf","Vazirmatn-Bold.ttf"]: fm.fontManager.addfont(str(R/"code/fonts"/f))
plt.rcParams.update({"font.family":"Vazirmatn","axes.unicode_minus":False,"figure.dpi":150,"savefig.dpi":200,"axes.spines.top":False,"axes.spines.right":False})
def fa(t): return str(t)  # matplotlib>=3.11 shapes/reorders RTL text natively (raqm); no reshaper needed
IND={"food_agri":"غذا و کشاورزی","pharma_medical":"دارو و تجهیزات پزشکی","parts_equipment":"قطعات و تجهیزات صنعتی","machinery":"ماشین‌آلات","energy_power":"انرژی و برق",
 "petrochem_chem":"پتروشیمی و شیمیایی","steel_metals":"فولاد و فلزات","transport_logistics":"حمل‌ونقل و لجستیک","industrial_it":"فناوری اطلاعات صنعتی","dual_use":"کاربرد دوگانه"}
PAR={"China":"چین","Russia":"روسیه","Spain":"اسپانیا","Oman":"عمان","Turkey":"ترکیه","UAE":"امارات","Brazil":"برزیل","Germany":"آلمان","India":"هند","Pakistan":"پاکستان","Iraq":"عراق","Azerbaijan":"آذربایجان","HongKong":"هنگ‌کنگ","Afghanistan":"افغانستان"}
CRIT={"strategic":"اهمیت راهبردی","network":"اهمیت شبکه‌ای","damage":"شدت آسیب","revival":"امکان احیا","tech":"ارتقای فناوری","employment":"اشتغال/منطقه‌ای","import_dep":"وابستگی وارداتی","cost_eff":"هزینه‌اثربخشی","institutional":"امکان نهادی","rent_risk_rev":"ریسک رانت (معکوس)"}
C1,C2,C3,GR="#1f4e79","#d98324","#6b9e78","#8a8f98"
def save(name): plt.tight_layout(); plt.savefig(F/f"{name}.png"); plt.close()

# F1 partner shares
fl=pd.read_csv(D/"iran_partner_flows.csv"); fig,ax=plt.subplots(1,2,figsize=(10,4))
for a,(ser,title) in zip(ax,[("imports_BACI_2024","واردات ایران، ۲۰۲۴ (BACI)"),("imports_IRICA_SY1403","واردات ایران، ۱۴۰۳ (گمرک)")]):
    g=fl[fl.series==ser]; tot=g[g.partner=="ALL"].value_usd_bn.iloc[0]; g=g[g.partner!="ALL"].sort_values("value_usd_bn"); 
    a.barh([fa(PAR.get(p,p)) for p in g.partner],g.value_usd_bn/tot*100,color=[C2 if p=="China" else C1 for p in g.partner])
    a.set_title(fa(title)); a.set_xlabel(fa("سهم از کل واردات (درصد)"))
save("F1_import_origins")

# F2 complementarity vs similarity
cp=pd.read_csv(D/"complementarity.csv",index_col=0); fig,ax=plt.subplots(figsize=(7,4)); x=np.arange(len(cp)); w=.27
ax.bar(x-w,cp.michaely_tdm*100,w,color=C1,label=fa("مکملی (واردات TDM)")); ax.bar(x,cp.michaely_baci_top10*100,w,color=C3,label=fa("مکملی (۱۰ قلم BACI)")); ax.bar(x+w,cp.finger_kreinin_lower_bound*100,w,color=C2,label=fa("شباهت صادراتی (کران پایین)"))
ax.set_xticks(x); ax.set_xticklabels([fa(PAR[p]) for p in cp.index]); ax.set_ylabel(fa("امتیاز (۰ تا ۱۰۰)")); ax.legend(frameon=False,fontsize=8); save("F2_complementarity")

# F3 industry priority heatmap
ip=pd.read_csv(D/"industry_priority.csv",index_col=0).sort_values("weighted_sum",ascending=False); cols=list(CRIT)
fig,ax=plt.subplots(figsize=(10,4.8)); im=ax.imshow(ip[cols].values,cmap="Blues",vmin=1,vmax=5,aspect="auto")
ax.set_xticks(range(len(cols))); ax.set_xticklabels([fa(CRIT[c]) for c in cols],rotation=40,ha="right",fontsize=8); ax.set_yticks(range(len(ip))); ax.set_yticklabels([fa(f"{IND[i]}  ({s:.2f})") for i,s in zip(ip.index,ip.weighted_sum)],fontsize=8)
for i in range(len(ip)):
    for j,c in enumerate(cols): ax.text(j,i,int(ip[c].iloc[i]),ha="center",va="center",color="white" if ip[c].iloc[i]>=4 else "black",fontsize=8)
ax.set_title(fa("امتیاز ۱ تا ۵ هر صنعت در معیارهای جدول ۴ (داخل پرانتز: مجموع وزنی)"),fontsize=9); save("F3_industry_matrix")

# F4 rank stability
st=pd.read_csv(D/"industry_rank_stability.csv").sort_values("p_top6"); fig,ax=plt.subplots(figsize=(7,4))
ax.barh([fa(IND[i]) for i in st.industry],st.p_top6*100,color=[C3 if p>=.7 else (C2 if p>=.4 else GR) for p in st.p_top6]); ax.axvline(50,ls="--",color="k",lw=.6)
ax.set_xlabel(fa("احتمال قرار گرفتن در ۶ صنعت برتر (درصد از ۵٬۰۰۰ اجرا)")); save("F4_rank_stability")

# F5 partner fit heatmap (eligible sources only)
pf=pd.read_csv(D/"partner_fit.csv"); pf.loc[~pf.eligible_source,"partner_fit"]=np.nan
pv=pf.pivot(index="industry",columns="partner",values="partner_fit").reindex(index=[i for i in IND if i in set(pf.industry)],columns=["China","Russia","Spain","Oman"])
fig,ax=plt.subplots(figsize=(6.5,4.6)); im=ax.imshow(pv.values,cmap="Oranges",vmin=1,vmax=5,aspect="auto"); ax.set_xticks(range(4)); ax.set_xticklabels([fa(PAR[c]) for c in pv.columns]); ax.set_yticks(range(len(pv))); ax.set_yticklabels([fa(IND[i]) for i in pv.index],fontsize=8)
for i in range(pv.shape[0]):
    for j in range(4):
        v=pv.values[i,j]; ax.text(j,i,"—" if np.isnan(v) else f"{v:.1f}",ha="center",va="center",fontsize=8)
ax.set_title(fa("برازش شریک برای هر صنعت (— : شریک تأمین‌کنندهٔ مناسب نیست)"),fontsize=9); save("F5_partner_fit")

# F6 scenarios
sc=pd.read_csv(D/"scenario_simulation.csv"); S={"S1_china_concentration":"تمرکز بر چین","S2_partner_diversification":"تنوع شرکا","S3_domestic_capacity":"توان داخلی"}; WS={"A_durable_ceasefire_relief":"الف: آتش‌بس پایدار و کاهش تحریم","B_prolonged_coercive_bargaining":"ب: چانه‌زنی اجباری طولانی","C_escalation":"ج: تشدید"}
fig,axs=plt.subplots(1,2,figsize=(11,4),sharey=False)
for a,(m,t) in zip(axs,[("mean_shortfall","میانگین کمبود تأمین"),("p95_shortfall","کمبود تأمین در صدک ۹۵")]):
    for k,(s,c) in enumerate(zip(S,[C2,C1,C3])):
        g=sc[sc.strategy==s]; a.bar(np.arange(3)+(k-1)*.27,g[m]*100,.27,color=c,label=fa(S[s]))
    a.set_xticks(range(3)); a.set_xticklabels([fa(WS[w]) for w in WS],fontsize=7); a.set_title(fa(t)); a.set_ylabel(fa("درصد از حجم تأمین"))
axs[0].legend(frameon=False,fontsize=8); save("F6_scenarios")

# F7 sensitivity
se=pd.read_csv(D/"scenario_sensitivity.csv"); fig,axs=plt.subplots(1,2,figsize=(10,3.8))
for a,(m,t) in zip(axs,[("mean_shortfall","میانگین"),("p95_shortfall","صدک ۹۵")]):
    for s,c in zip(S,[C2,C1,C3]): g=se[se.strategy==s]; a.plot(g.china_p*100,g[m]*100,marker="o",color=c,label=fa(S[s]))
    a.set_xlabel(fa("احتمال سالانهٔ اختلال تأمین از چین (درصد)")); a.set_ylabel(fa("کمبود تأمین (درصد)")); a.set_title(fa(t))
axs[0].legend(frameon=False,fontsize=8); save("F7_breakeven")

# F8 ECI
ec=pd.read_csv(D/"eci_ranks.csv").sort_values("atlas_rank_2024",ascending=False); fig,ax=plt.subplots(figsize=(6,3.6))
ax.barh([fa(PAR.get(c,"ایران")) if c!="Iran" else fa("ایران") for c in ec.country],ec.atlas_eci,color=[C2 if c=="Iran" else C1 for c in ec.country])
for i,(v,r) in enumerate(zip(ec.atlas_eci,ec.atlas_rank_2024)): ax.text(v+(.03 if v>=0 else -.03),i,fa(f"رتبه {r}"),va="center",ha="left" if v>=0 else "right",fontsize=8)
ax.axvline(0,color="k",lw=.6); ax.set_xlabel(fa("شاخص پیچیدگی اقتصادی (اطلس، داده ۲۰۲۴)")); ax.set_xlim(-1,1.7); save("F8_eci")
print("figures done")

# F9 correlated disruptions (state B) and valuation break-even
cr=pd.read_csv(D/"scenario_correlation.csv"); vb=pd.read_csv(D/"valuation_breakeven.csv")
SN={"S1_china_concentration":"تمرکز بر چین","S2_partner_diversification":"تنوع شرکا","S3_domestic_capacity":"توان داخلی"}
fig,axs=plt.subplots(1,2,figsize=(10,3.8))
g=cr[cr.world_state=="B_prolonged_coercive_bargaining"]
for (s,col) in zip(SN,[C2,C1,C3]):
    h=g[g.strategy==s]; axs[0].plot(h.rho,h.p95_shortfall*100,marker="o",color=col,label=fa(SN[s]))
axs[0].set_xlabel(fa("ضریب بار عامل مشترک (هم‌بستگی اختلال‌ها)")); axs[0].set_ylabel(fa("صدک ۹۵ کمبود (٪)")); axs[0].set_title(fa("حالت ب: اثر هم‌بستگی بر دُم"),fontsize=9); axs[0].legend(frameon=False,fontsize=8)
b=vb[vb.measure=="p95_shortfall"]; xs=np.arange(2); w=.35
for i,(st,lab) in enumerate([("B_prolonged_coercive_bargaining","حالت ب"),("C_escalation","حالت ج")]):
    h=b[b.world_state==st].set_index("alternative").lambda_breakeven
    axs[1].bar(xs+(i-.5)*w,[h["S2_partner_diversification"],h["S3_domestic_capacity"]],w,label=fa(lab),color=[C1,C2][i])
axs[1].set_xticks(xs); axs[1].set_xticklabels([fa("تنوع شرکا"),fa("توان داخلی")]); axs[1].set_ylabel(fa("ضریب سربه‌سر (نقطهٔ پریمیوم به ازای هر نقطهٔ کمبود دُم)")); axs[1].set_title(fa("ارزشی که کمبود دُم باید داشته باشد تا جایگزین‌ها بهتر شوند"),fontsize=9); axs[1].legend(frameon=False,fontsize=8)
save("F9_correlation_valuation")
