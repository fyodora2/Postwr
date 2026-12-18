"""Data charts for the illustrative application (all values read from data/*.csv or stated cards)."""
from figstyle import *
import pandas as pd
import numpy as np

D = OUT.parent.parent / "data"
FA_NAME = {"China": "چین", "Turkey": "ترکیه", "UAE": "امارات", "Germany": "آلمان", "India": "هند", "Brazil": "برزیل", "HongKong": "هنگ‌کنگ",
           "Russia": "روسیه", "Iraq": "عراق", "Pakistan": "پاکستان", "Afghanistan": "افغانستان", "Azerbaijan": "جمهوری آذربایجان", "Spain": "اسپانیا",
           "Oman": "عمان", "Other": "سایر"}


def d01_basket():
    fig, ax = plt.subplots(figsize=(W, 2.6))
    data = [("صادرات غیرنفتی", [("پتروشیمی و فرآورده‌های نفتی", 49), ("معدن و مواد معدنی", 25), ("کالای صنعتی", 17), ("کشاورزی", 9)]),
            ("واردات", [("کالای واسطه‌ای", 72), ("کالای مصرفی", 14), ("کالای سرمایه‌ای", 14)])]
    cols = [NAVY, STEEL, SKY, "#C9D6E6"]
    for i, (name, parts) in enumerate(data):
        left = 0
        for j, (lab, v) in enumerate(parts):
            ax.barh(i, v, left=left, color=cols[j], edgecolor="white", height=0.55)
            ax.text(left + v / 2, i, fa(v) + "٪", ha="center", va="center", color="white" if j < 2 else "#111", fontsize=10.5)
            ax.text(left + v / 2, i + 0.42, lab, ha="center", va="bottom", fontsize=9.2, color="#222")
            left += v
    ax.set_yticks([0, 1]); ax.set_yticklabels([d[0] for d in data], fontsize=11)
    ax.set_xlim(0, 100); ax.set_ylim(1.9, -0.55); ax.set_xticks([])
    ax.spines["bottom"].set_visible(False); rtl_h(ax)
    save(fig, "d01_basket")


def d02_origins():
    df = pd.read_csv(D / "iran_partner_flows.csv")
    fig, axes = plt.subplots(1, 2, figsize=(W, 3.1), sharey=False)
    for ax, (series, title) in zip(axes, [("imports_IRICA_SY1403", "واردات، گمرک ایران ۱۴۰۳"), ("imports_BACI_2024", "واردات، پایگاه بین‌المللی ۲۰۲۴")]):
        s = df[df.series == series]
        tot = float(s[s.partner == "ALL"].value_usd_bn.iloc[0])
        s = s[s.partner != "ALL"].sort_values("value_usd_bn", ascending=False).head(5)
        shares = s.value_usd_bn / tot * 100
        cols = [RED if p == "China" else (AMBER if p == "UAE" else STEEL) for p in s.partner]
        ax.barh(range(len(s)), shares, color=cols, height=0.62)
        for i, v in enumerate(shares):
            ax.text(v + 0.8, i, fa(v, 1) + "٪", va="center", ha="right", fontsize=10)
        ax.set_yticks(range(len(s))); ax.set_yticklabels([FA_NAME[p] for p in s.partner], fontsize=10.5)
        ax.invert_yaxis(); ax.set_xlim(0, 50); rtl_h(ax); ax.set_xticks([0, 10, 20, 30, 40, 50])
        ax.xaxis.set_major_formatter(plt.FuncFormatter(fa_fmt(0)))
        ax.set_title(title, fontsize=11, pad=6)
        ax.set_xlabel("سهم از کل واردات (درصد)", fontsize=10)
    fig.tight_layout(w_pad=2.2)
    save(fig, "d02_origins")


def d03_effective():
    df = pd.read_csv(D / "effective_china_share.csv")
    fig, ax = plt.subplots(figsize=(W, 2.9))
    ax.plot(df.theta_china_origin_in_UAE_route, df.effective_china_share_pct, color=RED, lw=2, marker="o", ms=5)
    ax.axhline(26.7, color=GREY, ls="--", lw=0.9)
    ax.text(0.5, 26.7 - 1.7, "سهم مستقیم چین، ۲۶٫۷٪", ha="left", fontsize=9.5, color=GREY)
    for x, y in zip(df.theta_china_origin_in_UAE_route, df.effective_china_share_pct):
        ax.text(x, y + 1.1, fa(y, 1) + "٪", ha="center", fontsize=10)
    ax.set_xlim(-0.03, 0.53); ax.set_ylim(20, 47)
    ax.set_xlabel("سهم کالای با منشأ چینی در مسیر امارات (فرض)", fontsize=10.5); ax.set_ylabel("سهم مؤثر چین (درصد)", fontsize=10.5)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(fa_fmt(1))); ax.yaxis.set_major_formatter(plt.FuncFormatter(fa_fmt(0)))
    ax.invert_xaxis(); ax.yaxis.tick_right(); ax.yaxis.set_label_position("right"); ax.spines["right"].set_visible(True); ax.spines["left"].set_visible(False)
    save(fig, "d03_effective")


def d04_hhi():
    df = pd.read_csv(D / "concentration.csv")
    lab = {"imports_IRICA_SY1403": "واردات\nگمرک ایران", "imports_BACI_2024": "واردات\nپایگاه بین‌المللی",
           "exports_IRICA_SY1403": "صادرات\nگمرک ایران", "exports_BACI_2024": "صادرات\nپایگاه بین‌المللی"}
    order = ["imports_IRICA_SY1403", "imports_BACI_2024", "exports_IRICA_SY1403", "exports_BACI_2024"]
    fig, ax = plt.subplots(figsize=(W, 2.9))
    v = [float(df[df.series == k].hhi_lower_bound.iloc[0]) for k in order]
    cols = [STEEL, SKY, NAVY, "#7E93AE"]
    ax.bar(range(4), v, color=cols, width=0.6)
    for i, y in enumerate(v):
        ax.text(i, y + 40, fa(round(y)), ha="center", fontsize=10.5)
    ax.axhline(1500, color=GREY, ls="--", lw=0.9); ax.axhline(2500, color=RED, ls="--", lw=0.9)
    ax.text(3.45, 1500 + 40, "آستانهٔ تمرکز متوسط ۱۵۰۰", ha="right", fontsize=9.3, color=GREY)
    ax.text(3.45, 2500 + 40, "آستانهٔ تمرکز بالا ۲۵۰۰", ha="right", fontsize=9.3, color=RED)
    ax.set_xlim(-0.5, 5.2)
    ax.set_xticks(range(4)); ax.set_xticklabels([lab[k] for k in order], fontsize=10)
    ax.set_ylim(0, 2900); ax.yaxis.set_major_formatter(plt.FuncFormatter(fa_fmt(0)))
    ax.set_ylabel("حد پایین شاخص هرفیندال-هیرشمن", fontsize=10.5)
    ax.invert_xaxis(); ax.yaxis.tick_right(); ax.yaxis.set_label_position("right"); ax.spines["right"].set_visible(True); ax.spines["left"].set_visible(False)
    save(fig, "d04_hhi")


def d05_complementarity():
    df = pd.read_csv(D / "complementarity.csv", index_col=0)
    order = ["China", "Spain", "Russia", "Oman"]
    fig, ax = plt.subplots(figsize=(W, 2.9))
    x = np.arange(4); w = 0.36
    a = [df.loc[k, "michaely_tdm"] * 100 for k in order]; b = [df.loc[k, "michaely_baci_top10"] * 100 for k in order]
    ax.bar(x - w / 2, a, w, color=NAVY, label="سبد واردات ۲۵ فصل کالایی (مانیتور داده‌های تجاری)")
    ax.bar(x + w / 2, b, w, color=SKY, label="ده فصل نخست واردات (پایگاه بین‌المللی)")
    for i in range(4):
        ax.text(x[i] - w / 2, a[i] + 1.2, fa(a[i], 1), ha="center", fontsize=9.8); ax.text(x[i] + w / 2, b[i] + 1.2, fa(b[i], 1), ha="center", fontsize=9.8)
    ax.set_xticks(x); ax.set_xticklabels([FA_NAME[k] for k in order], fontsize=11); ax.set_ylim(0, 82)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(fa_fmt(0))); ax.set_ylabel("شاخص مکملی میکلی (صفر تا صد)", fontsize=10.5)
    ax.legend(frameon=False, fontsize=9.5, loc="upper left")
    ax.invert_xaxis(); ax.yaxis.tick_right(); ax.yaxis.set_label_position("right"); ax.spines["right"].set_visible(True); ax.spines["left"].set_visible(False)
    save(fig, "d05_complementarity")


def d06_eci():
    df = pd.read_csv(D / "eci_ranks.csv").sort_values("atlas_rank_2024")
    fig, ax = plt.subplots(figsize=(W, 2.6))
    names = [{"Iran": "ایران"}.get(c, FA_NAME.get(c, c)) for c in df.country]
    cols = [RED if c == "Iran" else STEEL for c in df.country]
    ax.barh(range(len(df)), df.atlas_eci, color=cols, height=0.55)
    for i, (r, e) in enumerate(zip(df.atlas_rank_2024, df.atlas_eci)):
        lab = (f"{fa(e, 2)}" if e >= 0 else f"منفی {fa(abs(e), 2)}") + f"  (رتبهٔ {fa(int(r))})"
        ax.text(e + 0.05 if e >= 0 else 0.05, i, lab, va="center", ha="right", fontsize=10)
    ax.set_yticks(range(len(df))); ax.set_yticklabels(names, fontsize=11); ax.invert_yaxis()
    ax.axvline(0, color="#333", lw=0.8); ax.set_xlim(-1.0, 2.0); rtl_h(ax)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, p: fa(v, 1).replace("-", "\u2212")))
    ax.set_xlabel("شاخص پیچیدگی اقتصادی، ۲۰۲۴", fontsize=10.5)
    save(fig, "d06_eci")


def d07_mcdm():
    pri = pd.read_csv(D / "industry_priority.csv", index_col=0)
    st = pd.read_csv(D / "industry_rank_stability.csv", index_col=0)
    fa_ind = {"parts_equipment": "قطعات و تجهیزات", "food_agri": "غذا و کشاورزی", "energy_power": "انرژی و برق", "machinery": "ماشین‌آلات",
              "transport_logistics": "حمل‌ونقل و لجستیک", "industrial_it": "فناوری صنعتی", "steel_metals": "فولاد و فلزات",
              "pharma_medical": "دارو و تجهیزات پزشکی", "petrochem_chem": "پتروشیمی و شیمیایی", "dual_use": "کاربرد دوگانه"}
    st = st.sort_values("mean_rank")
    fig, ax = plt.subplots(figsize=(W, 3.5))
    y = np.arange(len(st))
    ax.hlines(y, st.p05, st.p95, color=SKY, lw=6, zorder=1)
    ax.scatter(st.mean_rank, y, color=NAVY, s=46, zorder=3)
    for i, (k, r) in enumerate(st.iterrows()):
        ax.text(r.p95 + 0.25, i, f"{fa(round(r.p_top6 * 100))}٪", va="center", ha="right", fontsize=9.8, color=RED if k == "dual_use" else "#222")
    ax.set_yticks(y); ax.set_yticklabels([fa_ind[k] for k in st.index], fontsize=10.5); ax.invert_yaxis()
    ax.set_xlim(0.5, 11.6); ax.set_xticks(range(1, 11)); ax.xaxis.set_major_formatter(plt.FuncFormatter(fa_fmt(0)))
    ax.set_xlabel("رتبه (۱ بهترین)؛ نقطه میانگین، نوار از صدک پنجم تا نود و پنجم", fontsize=10)
    ax.set_ylim(len(st) - 0.4, -0.6); rtl_h(ax)
    save(fig, "d07_mcdm")


def d08_scenarios():
    df = pd.read_csv(D / "scenario_simulation.csv")
    st = {"S1_china_concentration": "تمرکز بر چین", "S2_partner_diversification": "تنوع شرکا", "S3_domestic_capacity": "توان داخلی"}
    ws = {"A_durable_ceasefire_relief": "وضعیت الف", "B_prolonged_coercive_bargaining": "وضعیت ب", "C_escalation": "وضعیت پ"}
    cols = {"S1_china_concentration": RED, "S2_partner_diversification": STEEL, "S3_domestic_capacity": GREEN}
    fig, axes = plt.subplots(1, 2, figsize=(W, 3.0), sharey=False)
    for ax, (col, title) in zip(axes, [("mean_shortfall", "کمبود میانگین (درصد از حجم تأمین)"), ("p95_shortfall", "کمبود در صدک نود و پنجم (درصد)")]):
        for j, (s, lab) in enumerate(st.items()):
            v = [float(df[(df.strategy == s) & (df.world_state == w)][col].iloc[0]) * 100 for w in ws]
            xs = np.arange(3) + (j - 1) * 0.27
            ax.bar(xs, v, 0.25, color=cols[s], label=lab)
            for x, y in zip(xs, v):
                ax.text(x, y + 0.8, fa(y, 0), ha="center", fontsize=9)
        ax.set_xticks(range(3)); ax.set_xticklabels(list(ws.values()), fontsize=10)
        ax.set_title(title, fontsize=10.5, pad=5); ax.yaxis.set_major_formatter(plt.FuncFormatter(fa_fmt(0)))
        ax.invert_xaxis(); ax.yaxis.tick_right(); ax.spines["right"].set_visible(True); ax.spines["left"].set_visible(False)
    axes[0].set_ylim(0, 20); axes[1].set_ylim(0, 58)
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, frameon=False, fontsize=10, bbox_to_anchor=(0.5, -0.05))
    fig.tight_layout(w_pad=2.0, rect=(0, 0.05, 1, 1))
    save(fig, "d08_scenarios")


def d09_sensitivity():
    df = pd.read_csv(D / "scenario_sensitivity.csv")
    st = {"S1_china_concentration": ("تمرکز بر چین", RED), "S2_partner_diversification": ("تنوع شرکا", STEEL), "S3_domestic_capacity": ("توان داخلی", GREEN)}
    fig, axes = plt.subplots(1, 2, figsize=(W, 2.9))
    for ax, (col, title) in zip(axes, [("mean_shortfall", "کمبود میانگین"), ("p95_shortfall", "کمبود در صدک نود و پنجم")]):
        for s, (lab, c) in st.items():
            d = df[df.strategy == s].sort_values("china_p")
            ax.plot(d.china_p * 100, d[col] * 100, color=c, lw=2, marker="o", ms=3.5, label=lab)
        ax.set_title(title, fontsize=10.5, pad=5)
        ax.set_xlabel("احتمال اختلال تأمین از چین (درصد)", fontsize=9.8)
        ax.xaxis.set_major_formatter(plt.FuncFormatter(fa_fmt(0))); ax.yaxis.set_major_formatter(plt.FuncFormatter(fa_fmt(0)))
        ax.invert_xaxis(); ax.yaxis.tick_right(); ax.spines["right"].set_visible(True); ax.spines["left"].set_visible(False)
    axes[0].set_ylabel("کمبود (درصد از تقاضا)", fontsize=9.8); axes[0].yaxis.set_label_position("right")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, frameon=False, fontsize=10, bbox_to_anchor=(0.5, -0.06))
    fig.tight_layout(w_pad=2.0, rect=(0, 0.06, 1, 1))
    save(fig, "d09_sensitivity")


def d10_iran8994():
    fig, ax = plt.subplots(figsize=(W, 2.7))
    labs = ["رشد واقعی تولید ناخالص\n(میانگین سالانه)", "رشد ارزش افزودهٔ صنعت\n(دو سال نخست)", "رشد ارزش افزودهٔ صنعت\n(سه سال پایانی)", "رشد صادرات غیرنفتی\n(میانگین سالانه)"]
    v = [7, 15, 4, 26]
    ax.bar(range(4), v, color=[STEEL, NAVY, SKY, GREEN], width=0.58)
    for i, y in enumerate(v):
        ax.text(i, y + 0.7, fa(y) + "٪", ha="center", fontsize=10.5)
    ax.set_xticks(range(4)); ax.set_xticklabels(labs, fontsize=9.6); ax.set_ylim(0, 31)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(fa_fmt(0))); ax.set_ylabel("درصد در سال", fontsize=10.5)
    ax.invert_xaxis(); ax.yaxis.tick_right(); ax.yaxis.set_label_position("right"); ax.spines["right"].set_visible(True); ax.spines["left"].set_visible(False)
    save(fig, "d10_iran8994")


if __name__ == "__main__":
    for fn in (d01_basket, d02_origins, d03_effective, d04_hhi, d05_complementarity, d06_eci, d07_mcdm, d08_scenarios, d09_sensitivity, d10_iran8994):
        try:
            fn()
        except Exception as e:
            import traceback; traceback.print_exc()
