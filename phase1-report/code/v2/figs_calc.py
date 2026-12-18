"""Calculation and framework figures: analysis map (f14), worked numerical examples (d11), framework yield (f15).
All numbers are read from data/*.csv; text is Persian only (B Nazanin), Persian digits."""
from figstyle import *
import numpy as np
import pandas as pd
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent.parent / "data"


def _t(ax, x, y, s, **kw):
    kw.setdefault("ha", "right"); kw.setdefault("va", "center"); kw.setdefault("fontsize", 9.5)
    return ax.text(x, y, s, **kw)


def f14_analysis_map():
    fig, ax = canvas(W, 6.6, (0, 100), (0, 100))
    heads = [(99, "ورودی"), (72, "محاسبه"), (44, "خروجی"), (14, "فرضیه یا هدف")]
    cols = [(60, 38), (33, 38), (5, 27), (1, 13)]
    xs = [(61, 38), (34, 26), (8, 25), (1, 6)]
    # column geometry (right to left): input | calc | output | hypothesis
    geo = [(62, 37), (36, 25), (9, 26), (1, 7)]
    for (x, w), (_, h) in zip(geo, heads):
        ax.text(x + w - 0.5, 97, h, ha="right", va="center", fontsize=11.5, fontweight="bold", color=NAVY)
    rows = [
        ("تمرکز و سهم مؤثر", "آمار گمرک ایران ۱۴۰۳\nو پایگاه بین‌المللی ۲۰۲۴", "مجموع مربع سهم‌ها؛\nسهم مستقیم + ضریب منشأ\n× سهم مسیر امارات", "حد پایین تمرکز ۱۹۵۷ تا ۱۹۹۳\nسهم مؤثر چین ۲۶٫۷ تا ۴۱٫۹٪", "ف۱"),
        ("مکمل تجاری", "صادرات چهار شریک و\nواردات ایران (۲۵ و ۱۰ فصل)", "یک منهای نصف مجموع\nتفاضل سهم‌ها", "چین ۰٫۶۷۵ و اسپانیا ۰٫۵۷۸\nیا ۰٫۵۰۱ و ۰٫۵۰۲", "ف۲"),
        ("رتبه‌بندی صنایع", "نمرهٔ ده معیار برای\nده صنعت و وزن معیارها", "مجموع وزنی، تاپسیس،\n۵۰۰۰ تکرار تصادفی وزن", "احتمال حضور در شش برتر\n(۹۶٪ تا ۱٪)", "اولویت"),
        ("برازش شریک", "صادرات شریک، تقاضای واردات،\nنمرهٔ تحریم و فناوری", "مجموع وزنی پنج مؤلفه\nبا شرط نقش منبع", "چین در ۶ از ۹ صنعت پیشرو؛\nاسپانیا میانگین ۲٫۴۶", "ف۶"),
        ("سناریوی تأمین", "ترکیب تأمین سه راهبرد\nو احتمال اختلال در سه وضعیت", "۲۰ هزار سال فرضی،\nشدت بتا، همبستگی کاپولا", "کمبود میانگین و صدک ۹۵؛\nآستانهٔ حدود ۱۰٪", "ف۵"),
    ]
    h = 15.2; gap = 2.6; y0 = 78.5
    for i, (name, inp, calc, out, hyp) in enumerate(rows):
        y = y0 - i * (h + gap)
        ax.add_patch(Rectangle((0.3, y - 1.2), 99.2, h + 2.4, fc="#F5F7FA", ec=LGREY, lw=0.6, zorder=0))
        ax.text(99, y + h - 1.2, name, ha="right", va="center", fontsize=10.5, fontweight="bold", color=STEEL)
        for (x, w), txt, fc, ec in zip(geo, [inp, calc, out, hyp], ["white", PALE, "white", NAVY], [STEEL, NAVY, GREEN, NAVY]):
            box(ax, x, y, w, h - 4.2, txt, fc=fc, ec=ec, size=9.3, tc="white" if fc == NAVY else "#111",
                bold=(fc == NAVY))
        for (x1, w1), (x2, w2) in zip(geo[:-1], geo[1:]):
            arrow(ax, x1 - 0.2, y + (h - 4.2) / 2, x2 + w2 + 0.2, y + (h - 4.2) / 2, color=GREY, lw=1.0, ms=9)
    ax.text(50, 1.2, "پنج محاسبه با داده‌های باز؛ فرضیه‌های ف۳ و ف۴ با شواهد کیفی بررسی شده‌اند", ha="center", fontsize=9.3, color=GREY)
    save(fig, "f14_analysis_map")


def d11_worked():
    fl = pd.read_csv(DATA / "iran_partner_flows.csv")
    g = fl[fl.series == "imports_IRICA_SY1403"]
    tot = float(g[g.partner == "ALL"].value_usd_bn.iloc[0])
    p = g[g.partner != "ALL"].copy()
    p["share"] = p.value_usd_bn / tot
    p["sq"] = p.share ** 2 * 10000
    fa_names = {"UAE": "امارات", "China": "چین", "Turkey": "ترکیه", "Germany": "آلمان", "India": "هند", "HongKong": "هنگ‌کنگ", "Russia": "روسیه"}
    p = p.sort_values("sq", ascending=False)

    fig = plt.figure(figsize=(W, 8.4))
    gs = fig.add_gridspec(3, 2, hspace=0.62, wspace=0.62, left=0.02, right=0.98, top=0.96, bottom=0.04)

    def title(ax, s, f):
        ax.set_title(s, loc="right", fontsize=10.5, fontweight="bold", color=NAVY, pad=6)
        ax.text(1.0, -0.2, f, transform=ax.transAxes, ha="right", va="top", fontsize=8.8, color=GREY, linespacing=1.3)

    # A: HHI
    ax = fig.add_subplot(gs[0, 1])
    ax.barh([fa_names[x] for x in p.partner], p.sq, color=[STEEL] * len(p), height=0.62)
    for i, v in enumerate(p.sq):
        ax.text(v + 20, i, fa(round(v), 0), va="center", ha="right", fontsize=8.5)
    ax.invert_yaxis(); rtl_h(ax); ax.set_xlim(1100, 0)
    ax.tick_params(labelsize=8.5); ax.xaxis.set_major_formatter(fa_fmt(0))
    ax.set_xlabel(f"مجموع = {fa(round(p.sq.sum()), 0)}", fontsize=9, labelpad=2)
    title(ax, "الف. شاخص تمرکز (واردات، گمرک ایران ۱۴۰۳)", "سهم هر شریک به توان دو، ضرب در ۱۰۰۰۰ و جمع\nحد پایین است، چون فقط شرکای اصلی در آمار آمده‌اند")

    # B: effective share
    ax = fig.add_subplot(gs[0, 0])
    ef = pd.read_csv(DATA / "effective_china_share.csv")
    th = ef.theta_china_origin_in_UAE_route.values; ev = ef.effective_china_share_pct.values
    ax.plot(th * 100, ev, color=NAVY, marker="o", lw=1.8)
    for t_, v_ in zip(th * 100, ev):
        ax.text(t_, v_ + 1.6, fa(v_, 1), ha="center", fontsize=8.5)
    ax.set_ylim(20, 48); ax.set_xlim(-6, 56)
    ax.set_xticks(th * 100); ax.xaxis.set_major_formatter(fa_fmt(0, True)); ax.yaxis.set_major_formatter(fa_fmt(0, True)); ax.tick_params(labelsize=8.5)
    ax.set_xlabel("سهم کالای چینی در واردات مسیر امارات", fontsize=9, labelpad=2)
    title(ax, "ب. سهم مؤثر چین در واردات", "سهم مستقیم ۲۶٫۷٪ + ضریب منشأ × سهم امارات ۳۰٫۴٪\nضریب منشأ مشاهده نشده و در چهار مقدار آزموده شده است")

    # C: Michaely decomposition
    ax = fig.add_subplot(gs[1, 1])
    cp = pd.read_csv(DATA / "complementarity.csv", encoding="utf-8-sig")
    cp = cp.rename(columns={cp.columns[0]: "partner"}).set_index("partner")
    names = {"China": "چین", "Spain": "اسپانیا", "Russia": "روسیه", "Oman": "عمان"}
    order = ["China", "Spain", "Russia", "Oman"]
    v1 = [cp.loc[k, "michaely_tdm"] for k in order]; v2 = [cp.loc[k, "michaely_baci_top10"] for k in order]
    x = np.arange(4); w = 0.36
    ax.bar(x - w / 2, v1, w, color=NAVY, label="سبد ۲۵ فصل")
    ax.bar(x + w / 2, v2, w, color=SKY, label="سبد ۱۰ فصل")
    for xi, a_, b_ in zip(x, v1, v2):
        ax.text(xi - w / 2, a_ + 0.02, fa(a_, 3), ha="center", fontsize=7.8); ax.text(xi + w / 2, b_ + 0.02, fa(b_, 3), ha="center", fontsize=7.8)
    ax.set_xticks(x); ax.set_xticklabels([names[k] for k in order], fontsize=9); ax.set_ylim(0, 0.85); ax.yaxis.set_major_formatter(fa_fmt(1)); ax.tick_params(labelsize=8.5)
    ax.legend(fontsize=8, frameon=False, loc="upper left")
    ax.invert_xaxis()
    title(ax, "پ. شاخص مکمل میکلی", "یک منهای نصف مجموع تفاضل مطلق سهم هر فصل کالایی\nدر واردات ایران و در صادرات شریک")

    # D: weighted sum
    ax = fig.add_subplot(gs[1, 0])
    ip = pd.read_csv(DATA / "industry_priority.csv", encoding="utf-8-sig"); ip = ip.rename(columns={ip.columns[0]: "ind"}).set_index("ind")
    crit = ["strategic", "network", "damage", "revival", "tech", "employment", "import_dep", "cost_eff", "institutional", "rent_risk_rev"]
    cn = ["اهمیت راهبردی", "پیوند شبکه‌ای", "شدت آسیب", "قابلیت احیا", "پتانسیل فناوری", "اشتغال", "وابستگی به واردات", "کارایی هزینه", "ظرفیت نهادی", "ریسک رانت"]
    Wt = np.array([15, 15, 10, 10, 10, 10, 10, 10, 5, 5]) / 100
    sc = ip.loc["parts_equipment", crit].values.astype(float)
    contrib = sc * Wt
    ax.barh(cn, contrib, color=STEEL, height=0.62)
    for i, (c_, s_, w_) in enumerate(zip(contrib, sc, Wt)):
        ax.text(c_ + 0.02, i, f"{fa(int(s_))} × {fa(w_, 2)}", va="center", ha="right", fontsize=8)
    ax.invert_yaxis(); rtl_h(ax); ax.set_xlim(0.95, 0); ax.tick_params(labelsize=8); ax.xaxis.set_major_formatter(fa_fmt(1))
    ax.set_xlabel(f"مجموع وزنی = {fa(contrib.sum(), 2)}", fontsize=9, labelpad=2)
    title(ax, "ت. مجموع وزنی (قطعات و تجهیزات)", "مجموع حاصل‌ضرب نمرهٔ هر معیار (۱ تا ۵) در وزن آن\nتاپسیس بر پایهٔ فاصله از بدترین و بهترین حالت محاسبه می‌شود")

    # E: loss distribution
    ax = fig.add_subplot(gs[2, 1])
    rng = np.random.default_rng(7)
    srcs = ["China", "Russia", "Spain", "Oman", "Others", "Domestic"]
    mixes = {"تمرکز بر چین": [.70, .05, .00, .10, .05, .10], "تنوع شرکا": [.40, .15, .08, .12, .15, .10]}
    pB = np.array([.20, .25, .40, .15, .30, .15])
    K = 200000
    hit = rng.random((K, 6)) < pB; sev = rng.beta(2, 3, (K, 6))
    bins = np.linspace(0, 0.8, 41)
    for (nm, mx), col in zip(mixes.items(), [AMBER, NAVY]):
        loss = (np.array(mx) * hit * sev).sum(1)
        ax.hist(loss, bins=bins, histtype="stepfilled", alpha=0.35 if col == AMBER else 0.45, color=col, label=nm, density=True)
        sim = pd.read_csv(DATA / "scenario_simulation.csv")
        key = "S1_china_concentration" if col == AMBER else "S2_partner_diversification"
        q = float(sim[(sim.strategy == key) & (sim.world_state == "B_prolonged_coercive_bargaining")].p95_shortfall.iloc[0])
        ax.axvline(q, color=col, lw=1.4, ls="--")
        ax.text(q + 0.006, ax.get_ylim()[1] * (0.86 if col == AMBER else 0.7), "صدک ۹۵: " + fa(q * 100, 1) + "٪", fontsize=8.3, color=col, ha="right")
    ax.set_xlim(0, 0.8); ax.xaxis.set_major_formatter(lambda v, _: fa(round(v * 100), 0) + "٪"); ax.set_yticks([]); ax.tick_params(labelsize=8.5)
    ax.legend(fontsize=8, frameon=False, loc="upper right"); ax.spines["left"].set_visible(False)
    ax.set_xlabel("کمبود تأمین در یک سال فرضی", fontsize=9, labelpad=2)
    title(ax, "ث. توزیع کمبود تأمین (وضعیت ب)", "کمبود = مجموع (سهم منبع × رخداد اختلال × شدت)\nشدت بتا با میانگین ۰٫۴؛ شکل از نمونهٔ ۲۰۰ هزار تکراری و خط‌ها از اجرای اصلی")

    # F: supply-fit scoring rule
    ax = fig.add_subplot(gs[2, 0])
    ax.axis("off"); ax.set_xlim(0, 100); ax.set_ylim(0, 100)
    edges = [("کمتر از ۰", 1), ("۰ تا ۱", 2), ("۱ تا ۲", 3), ("۲ تا ۳", 4), ("۳ و بیشتر", 5)]
    ax.text(99, 98, "نمرهٔ برازش تأمین به‌ازای میانهٔ لگاریتم ده‌دهی\nنسبت صادرات شریک به تقاضای واردات ایران", ha="right", va="top", fontsize=9, color="#111", linespacing=1.3)
    for i, (lab, s) in enumerate(edges):
        y = 66 - i * 12.5
        box(ax, 62, y, 36, 9.5, f"{lab}", fc=PALE if s < 5 else NAVY, ec=NAVY, size=9, tc="#111" if s < 5 else "white")
        box(ax, 44, y, 14, 9.5, fa(s), fc="white", ec=STEEL, size=9.5, bold=True)
    box(ax, 0, 20, 40, 30, "نمونه: غذا و کشاورزی،\nشریک چین\nمیانه ۰٫۳۵، نمرهٔ ۲\nشرط منبع بودن برقرار", fc="white", ec=GREEN, size=8.6, lw=1.3)
    ax.text(1.0, -0.07, "شریکی منبع تأمین شمرده می‌شود که نمرهٔ برازش تأمین او دست‌کم ۲ باشد", transform=ax.transAxes, ha="right", va="top", fontsize=8.8, color=GREY)
    ax.set_title("ج. قاعدهٔ نمره‌دهی برازش تأمین", loc="right", fontsize=10.5, fontweight="bold", color=NAVY, pad=6)
    save(fig, "d11_worked")


def f15_framework_yield():
    fig, ax = canvas(W, 6.7, (0, 100), (9, 100))
    heads = [(99.5, "گام الگو"), (82.5, "آنچه آزموده شد"), (58.5, "نتیجه"), (29.5, "قاعدهٔ تصمیم برای فاز دوم")]
    for x, t in heads:
        ax.text(x, 97.5, t, ha="right", va="center", fontsize=10.5, fontweight="bold", color=NAVY)
    rows = [
        ("۱. شوک", "کیفی", AMBER, "گونه‌شناسی نُه منشأ\nو چهار کانال؛ شاخص‌های\nمدیران خرید", "هر چهار کانال فعال است؛\nکانال غالب با وضعیت\nجهان فرق می‌کند", "هر صنعت با پرسش «کدام\nمنشأ، از کدام کانال»\nتوصیف شود"),
        ("۲. آسیب‌پذیری", "آزموده", GREEN, "تمرکز و سهم مؤثر\nشریک", "سهم چین ۲۶٫۷ تا ۴۱٫۹٪؛\nتمرکز واردات دست‌کم ۱۹۵۷", "سهم رسمی و سهم مؤثر\nهر دو، با دامنه گزارش\nشود"),
        ("۳. صنعت و حلقه", "آزموده، نمره‌ها داوری", GREEN, "غربال هفت‌فیلتری و\nده معیار وزنی", "پنج صنعت با پایداری ۷۵٪\nو بیشتر؛ یک صنعت رد\nو یکی مشروط", "فهرست کوتاه بر پایهٔ\nپایداری رتبه ساخته\nشود"),
        ("۴. شریک", "آزموده", GREEN, "مکمل‌بودن و برازش\nشریک", "هیچ شریکی در همهٔ صنایع\nپیشرو نیست؛ رتبهٔ چین و\nاسپانیا به سبد وابسته است", "نقش هر شریک (منبع یا\nمجرا) به‌تفکیک صنعت\nثبت شود"),
        ("۵. ابزار", "مشروط به احتمال‌ها", AMBER, "شبیه‌سازی سه راهبرد؛\nمسیر سه‌پرسشی\nتنظیم بازار", "تنوع شرکا دم ریسک را\nکوتاه می‌کند و از احتمال\nاختلال ۱۰٪ برتر است", "تنوع فقط در حلقه‌های\nپرریسک؛ ورود به بازار\nبا سه پرسش"),
        ("۶. آزمون سیاستی", "فاز دوم", RED, "آزمون میدانی\nدر آزمایشگاه سیاستی", "با داده‌های باز آزمودنی\nنیست", "با داده‌های میدانی و\nشرط خروج پیش از اجرا\nاجرا شود"),
    ]
    h = 13.4; gap = 1.4; y0 = 82.0
    for i, (st, chip, col, tested, res, rule) in enumerate(rows):
        y = y0 - i * (h + gap)
        ax.add_patch(FancyBboxPatch((83.5, y), 16.0, h, boxstyle="round,pad=0,rounding_size=1.2", fc=NAVY, ec=NAVY, zorder=2))
        ax.text(91.5, y + h * 0.66, st, ha="center", va="center", color="white", fontsize=9.6, fontweight="bold", zorder=3)
        ax.text(91.5, y + h * 0.27, chip, ha="center", va="center", color="#F2C37A" if col == AMBER else ("#9ED3BF" if col == GREEN else "#E8A29C"), fontsize=7.6, fontweight="bold", zorder=3)
        box(ax, 59.5, y, 23.0, h, tested, fc="white", ec=STEEL, size=8.4)
        box(ax, 30.0, y, 28.5, h, res, fc="white", ec=STEEL, size=8.4)
        box(ax, 0.5, y, 28.5, h, rule, fc=PALE, ec=NAVY, size=8.4)
    save(fig, "f15_framework_yield")


if __name__ == "__main__":
    f14_analysis_map(); d11_worked(); f15_framework_yield()
