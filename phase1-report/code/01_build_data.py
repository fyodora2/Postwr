"""Stage 2a: build analysis inputs from the evidence cards (values transcribed from sources S-094..S-101).
All numbers: USD billions (exports) or percent shares. No value is estimated; blanks stay blank (data gaps)."""
import pandas as pd, pathlib
D = pathlib.Path(__file__).resolve().parent.parent / "data"; D.mkdir(exist_ok=True)

# HS-chapter export values 2024, USD bn (Trade by Innerkore / CEPII BACI) -- S-096..S-099
chap = ["08","10","12","15","23","26","27","28","29","30","31","38","39","40","72","73","74","76","79","84","85","86","87","89","90"]
names = {"08":"میوه و خشکبار","10":"غلات","12":"دانه‌های روغنی","15":"چربی و روغن","23":"باقیمانده صنایع غذایی/خوراک دام",
 "26":"سنگ معدن","27":"سوخت‌های معدنی","28":"شیمیایی معدنی","29":"شیمیایی آلی","30":"دارو","31":"کود","38":"فراورده‌های شیمیایی متفرقه",
 "39":"پلاستیک","40":"لاستیک","72":"آهن و فولاد","73":"مصنوعات آهن/فولاد","74":"مس","76":"آلومینیوم","79":"روی","84":"ماشین‌آلات",
 "85":"تجهیزات الکتریکی","86":"تجهیزات ریلی","87":"خودرو و قطعات","89":"کشتی و شناور","90":"ابزار نوری/پزشکی/دقیق"}
exp = {  # partner exports by chapter, USD bn
"China":{"08":7.1,"10":1.0,"12":4.0,"15":3.9,"23":4.6,"26":1.7,"27":41.8,"28":26.8,"29":101.3,"30":17.9,"31":9.7,"38":34.0,"39":138.8,"40":37.9,"72":70.7,"73":101.3,"74":13.3,"76":37.7,"79":0.553,"84":630.1,"85":1076.0,"86":7.4,"87":206.0,"89":34.1,"90":84.7},
"Russia":{"08":0.057,"10":10.9,"12":1.1,"15":6.5,"23":2.2,"26":6.1,"27":235.5,"28":5.4,"29":1.6,"30":0.563,"31":15.1,"38":0.481,"39":2.6,"40":1.9,"72":12.5,"73":3.0,"74":5.2,"76":7.9,"79":0.0033,"84":4.2,"85":1.8,"86":0.827,"87":0.705,"89":0.027,"90":0.556},
"Spain":{"08":11.4,"10":0.505,"12":0.8145,"15":9.9,"23":1.8,"26":1.8,"27":20.2,"28":2.1,"29":8.8,"30":21.3,"31":1.6,"38":5.5,"39":15.2,"40":5.7,"72":8.4,"73":8.8,"74":5.3,"76":5.2,"79":1.6,"84":28.6,"85":22.2,"86":2.4,"87":67.1,"89":0.9185,"90":4.3},
"Oman":{"08":0.044,"10":0.0024,"12":0.000164,"15":0.184,"23":0.100,"26":2.0,"27":51.9,"28":0.5886,"29":2.6,"30":0.0765,"31":2.8,"38":0.0099,"39":1.7,"40":0.0207,"72":3.0,"73":0.3496,"74":0.0056,"76":1.1,"79":0.000967,"84":0.2796,"85":0.3185,"86":0.000431,"87":0.0593,"89":0.0057,"90":0.0088}}
totals = {"China":3600.0,"Russia":376.7,"Spain":394.7,"Oman":69.7}
rows=[]
for p,d in exp.items():
    for c in chap: rows.append(dict(partner=p,hs=c,name_fa=names[c],export_usd_bn=d[c],partner_total_usd_bn=totals[p]))
pd.DataFrame(rows).to_csv(D/"partner_exports_chapter.csv",index=False,encoding="utf-8-sig")

# Iran export shares (percent of 13.3B) -- S-094; chapters with no published share stay blank (data gap)
iran_exp = {"39":17.2,"08":10.1,"27":9.5,"29":9.5,"26":9.5,"72":8.1,"76":5.0,"74":4.7,"79":2.6,"84":1.3,"85":0.2,"87":0.2,"30":0.7}
# Iran import shares: BACI top-10 (S-100, total 22.6B) and Trade Data Monitor (S-101, total 68.55B)
imp_baci = {"84":15.1,"87":8.6,"10":8.4,"85":6.5,"12":6.3,"23":5.3,"90":5.0,"30":3.9,"39":3.2,"15":2.8}
imp_tdm  = {"84":14.16,"85":10.91,"10":7.48,"87":5.95,"90":3.17,"23":3.03,"12":2.95,"39":2.90,"29":2.89,"72":2.66,"40":2.04,"15":1.98,"38":1.76,"30":1.71,"27":1.14,"73":0.99,"28":0.89,"76":0.68,"31":0.60,"08":0.55}
pd.DataFrame([dict(hs=c,name_fa=names[c],iran_export_share_pct=iran_exp.get(c),iran_import_share_baci_pct=imp_baci.get(c),iran_import_share_tdm_pct=imp_tdm.get(c)) for c in chap]).to_csv(D/"iran_baskets_chapter.csv",index=False,encoding="utf-8-sig")

# Partner concentration inputs (S-086, S-087, S-052, S-053)
pd.DataFrame([
 dict(series="imports_BACI_2024",partner="China",value_usd_bn=8.94),dict(series="imports_BACI_2024",partner="Turkey",value_usd_bn=3.10),
 dict(series="imports_BACI_2024",partner="Brazil",value_usd_bn=3.00),dict(series="imports_BACI_2024",partner="Germany",value_usd_bn=1.30),
 dict(series="imports_BACI_2024",partner="India",value_usd_bn=1.25),dict(series="imports_BACI_2024",partner="ALL",value_usd_bn=22.6),
 dict(series="exports_BACI_2024",partner="China",value_usd_bn=4.44),dict(series="exports_BACI_2024",partner="Turkey",value_usd_bn=2.45),
 dict(series="exports_BACI_2024",partner="Pakistan",value_usd_bn=1.20),dict(series="exports_BACI_2024",partner="India",value_usd_bn=1.06),
 dict(series="exports_BACI_2024",partner="Azerbaijan",value_usd_bn=0.633),dict(series="exports_BACI_2024",partner="ALL",value_usd_bn=13.3),
 dict(series="imports_IRICA_SY1403",partner="UAE",value_usd_bn=21.981),dict(series="imports_IRICA_SY1403",partner="China",value_usd_bn=19.325),
 dict(series="imports_IRICA_SY1403",partner="Turkey",value_usd_bn=12.474),dict(series="imports_IRICA_SY1403",partner="Germany",value_usd_bn=2.430),
 dict(series="imports_IRICA_SY1403",partner="India",value_usd_bn=1.747),dict(series="imports_IRICA_SY1403",partner="HongKong",value_usd_bn=1.394),
 dict(series="imports_IRICA_SY1403",partner="Russia",value_usd_bn=1.350),dict(series="imports_IRICA_SY1403",partner="ALL",value_usd_bn=72.375),
 dict(series="exports_IRICA_SY1403",partner="China",value_usd_bn=14.854),dict(series="exports_IRICA_SY1403",partner="Iraq",value_usd_bn=11.941),
 dict(series="exports_IRICA_SY1403",partner="UAE",value_usd_bn=7.201),dict(series="exports_IRICA_SY1403",partner="Turkey",value_usd_bn=6.889),
 dict(series="exports_IRICA_SY1403",partner="Pakistan",value_usd_bn=2.423),dict(series="exports_IRICA_SY1403",partner="Afghanistan",value_usd_bn=2.414),
 dict(series="exports_IRICA_SY1403",partner="India",value_usd_bn=1.899),dict(series="exports_IRICA_SY1403",partner="ALL",value_usd_bn=57.844),
]).to_csv(D/"iran_partner_flows.csv",index=False)

# ECI ranks (S-089, S-090)
pd.DataFrame([
 dict(country="China",atlas_rank_2024=10,atlas_eci=1.27,oec_rank=24,oec_eci=1.06),
 dict(country="Spain",atlas_rank_2024=32,atlas_eci=0.81,oec_rank=None,oec_eci=None),
 dict(country="Russia",atlas_rank_2024=67,atlas_eci=0.24,oec_rank=None,oec_eci=None),
 dict(country="Iran",atlas_rank_2024=87,atlas_eci=-0.07,oec_rank=61,oec_eci=-0.01),
 dict(country="Oman",atlas_rank_2024=100,atlas_eci=-0.55,oec_rank=None,oec_eci=None)]).to_csv(D/"eci_ranks.csv",index=False)
print("data built")
