"""Schematic and narrative figures (all text B Nazanin, Persian digits)."""
from figstyle import *
import numpy as np


def f01_logic():
    fig, ax = canvas(W, 4.6, (0, 100), (0, 100))
    groups = [
        (74, "الف. مسئله و چارچوب", [("فصل ۱", "مسئله و سه وضعیت جهان"), ("فصل ۲", "تجربه‌ها و ادبیات"), ("فصل ۳", "چارچوب تحلیلی")]),
        (40, "ب. تحلیل", [("فصل ۴", "شوک و آسیب‌پذیری"), ("فصل ۵", "ژئواکونومی و شرکا"), ("فصل ۶", "تنظیم بازار"), ("فصل ۷", "کاربرد توضیحی")]),
        (6, "پ. شواهد و برنامه", [("فصل ۸", "شواهد و داده"), ("فصل ۹", "حکمرانی و کیفیت"), ("فصل ۱۰", "نقشهٔ فاز دوم")]),
    ]
    q = ["چرا مسئله مهم است؟", "چه چیزی و چگونه تحلیل می‌شود؟", "با چه شواهدی و گام بعد چیست؟"]
    ys = [78, 44, 10]
    for (gy, (_, head, items)), qq in zip(zip(ys, groups), q):
        ax.add_patch(Rectangle((2, gy - 4), 96, 25, fc="#F5F7FA", ec=LGREY, lw=0.8, zorder=0))
        ax.text(97, gy + 18, head, ha="right", va="center", fontsize=11.5, fontweight="bold", color=NAVY)
        ax.text(3, gy + 18, qq, ha="left", va="center", fontsize=10, color=GREY)
        n = len(items)
        bw = 22 if n == 4 else 28
        gap = (92 - n * bw) / (n - 1) if n > 1 else 0
        xs = [96 - bw - i * (bw + gap) for i in range(n)]
        for x, (c, t) in zip(xs, items):
            box(ax, x, gy - 1, bw, 15, f"{c}\n{t}", fc="white", ec=STEEL, size=10.5)
        for a, b in zip(xs[:-1], xs[1:]):
            arrow(ax, a - 0.3, gy + 6.5, b + bw + 0.3, gy + 6.5, color=STEEL, ms=10)
    arrow(ax, 50, 74, 50, 66, color=NAVY, lw=1.6); arrow(ax, 50, 40, 50, 32, color=NAVY, lw=1.6)
    save(fig, "f01_logic")


def f02_states():
    fig, ax = canvas(W, 3.5, (0, 100), (0, 100))
    ax.text(50, 96, "وضعیت امروز: جنگ تمام نشده و مذاکرهٔ جدی در جریان نیست (آذر ۱۴۰۵)", ha="center", fontsize=11, fontweight="bold", color=NAVY)
    cols = [(68, "وضعیت الف", "آتش‌بس پایدار", "بازسازی با ظرفیت‌های موجود؛\nشرکا رقابت می‌کنند", GREEN),
            (35, "وضعیت ب", "چانه‌زنی اجباری طولانی", "فشار مداوم، تأمین مقطعی؛\nتنوع شرکا و ذخیره مهم می‌شود", AMBER),
            (2, "وضعیت پ", "تشدید تنش", "قطع مسیرها و تحریم ثانویه؛\nتاب‌آوری داخلی اولویت می‌یابد", RED)]
    for x, h, t, d, col in cols:
        ax.add_patch(Rectangle((x, 38), 30, 50, fc="white", ec=col, lw=1.4))
        ax.add_patch(Rectangle((x, 78), 30, 10, fc=col, ec=col))
        ax.text(x + 15, 83, h, ha="center", va="center", color="white", fontsize=12, fontweight="bold")
        ax.text(x + 15, 69, t, ha="center", va="center", fontsize=11, fontweight="bold", color="#111")
        ax.text(x + 15, 52, d, ha="center", va="center", fontsize=10, color="#222", linespacing=1.3)
    ax.add_patch(Rectangle((2, 6), 96, 22, fc=PALE, ec=NAVY, lw=0.8))
    ax.text(50, 20, "الگو باید در هر سه وضعیت قابل‌دفاع باشد", ha="center", fontsize=11.5, fontweight="bold", color=NAVY)
    ax.text(50, 12, "اولویت‌های سیاستی ثابت‌اند؛ ترتیب و شدت ابزارها با وضعیت جهان تغییر می‌کند", ha="center", fontsize=10.5, color="#222")
    save(fig, "f02_states")


def f03_theory():
    fig, ax = canvas(W, 6.3, (0, 100), (0, 100))
    ax.text(88, 98, "جریان", ha="center", fontsize=11, fontweight="bold", color=NAVY)
    ax.text(52, 98, "آنچه می‌آموزد", ha="center", fontsize=11, fontweight="bold", color=NAVY)
    ax.text(13, 98, "جایگاه در مدل", ha="center", fontsize=11, fontweight="bold", color=NAVY)
    rows = [("۱. سیاست صنعتی و تحول ساختاری", "انتخاب صنعت و انضباط حمایت", "گام صنعت", NAVY),
            ("۲. پیچیدگی اقتصادی", "نزدیکی محصول به ظرفیت موجود", "نقشهٔ فرصت", NAVY),
            ("۳. زنجیرهٔ ارزش و تاب‌آوری", "گلوگاه، جایگزین‌پذیری، ذخیره", "ریسک تأمین", NAVY),
            ("۴. ژئواکونومی", "وابستگی به‌مثابهٔ اهرم", "گام شریک", NAVY),
            ("۵. مقیاس و مطالعهٔ تطبیقی", "اقتصاد مقیاس و تجربهٔ بازسازی", "بُعد مقیاس", NAVY),
            ("۶. بازیابی پس از درگیری", "مسیر بازیابی و ریسک بازگشت", "گام شوک", NAVY),
            ("۷. یادگیری و حکمرانی تجربه‌گرا", "بازنگری مستمر، آزمایشگاه سیاستی", "گام آزمون", STEEL),
            ("۸. رانت و حمایت مشروط", "رانت خلق‌کننده یا توزیعی", "قاعدهٔ خروج", STEEL),
            ("۹. تنظیم بازار و قیمت", "کنترل قیمت، یارانه، ورود دولت", "معیار ورود", STEEL),
            ("۱۰. روش و داده", "چندمعیاره، آمیخته، داده‌های یافتنی", "فصل ۳ و ۸", GREY)]
    h = 7.6; gap = 1.6
    for i, (a_, b_, c_, col) in enumerate(rows):
        y = 88 - i * (h + gap)
        box(ax, 62, y, 36, h, a_, fc=col, ec=col, tc="white", bold=True, size=10)
        box(ax, 28, y, 32, h, b_, fc="white", ec=STEEL, size=10)
        box(ax, 2, y, 24, h, c_, fc=PALE, ec=NAVY, size=10)
        arrow(ax, 61.8, y + h / 2, 60.2, y + h / 2, color=STEEL, ms=7)
        arrow(ax, 27.8, y + h / 2, 26.2, y + h / 2, color=STEEL, ms=7)
    save(fig, "f03_theory")


def f16_scope():
    fig, ax = canvas(W, 4.4, (0, 100), (0, 100))
    cols = [(68, "فاز نخست: این گزارش", NAVY,
             ["طراحی الگو و چارچوب ادبیات", "شاخص‌ها و روبریک امتیازدهی", "کاربرد توضیحی روی داده", "فهرست داده و نقشهٔ گردآوری"]),
            (35, "فاز دوم: ده ماه", STEEL,
             ["ردیف‌های ۳ تا ۱۰ پروپوزال", "مشاهده‌گاه و مطالعهٔ میدانی", "تحلیل ۶ تا ۸ صنعت و قیمت‌ها", "بستهٔ مقرراتی و گزارش جامع"]),
            (2, "مأموریت‌های مستمر", GREY,
             ["آزمایشگاه سیاستی", "گزارش سیاستی دوره‌ای", "رویداد", "گفتمان‌سازی"])]
    for x, head, col, items in cols:
        ax.add_patch(Rectangle((x, 8), 30, 84, fc="white", ec=col, lw=1.4))
        ax.add_patch(Rectangle((x, 78), 30, 14, fc=col, ec=col))
        ax.text(x + 15, 85, head, ha="center", va="center", color="white", fontsize=11, fontweight="bold")
        for k, it in enumerate(items):
            yy = 66 - k * 17
            ax.add_patch(Rectangle((x + 1.5, yy - 6), 27, 13, fc=PALE, ec=LGREY, lw=0.8))
            ax.text(x + 15, yy + 0.5, it, ha="center", va="center", fontsize=9.5, linespacing=1.2)
    arrow(ax, 67.8, 50, 65.2, 50, color=NAVY, lw=1.6, ms=10)
    arrow(ax, 34.8, 50, 32.2, 50, color=NAVY, lw=1.6, ms=10)
    save(fig, "f16_scope")


def f04_model():
    fig, ax = canvas(W, 4.3, (0, 100), (0, 100))
    steps = [("۱", "شوک", "منشأ و\nکانال اثر"), ("۲", "آسیب‌پذیری", "قرارگیری،\nحساسیت،\nظرفیت تطبیق"),
             ("۳", "صنعت", "غربال و\nامتیازدهی\nچندمعیاره"), ("۴", "شریک", "تناسب و\nنفوذ متقابل"),
             ("۵", "ابزار", "تجارت، سرمایه،\nبازار و نهاد"), ("۶", "آزمون", "سناریو و\nدروازه‌های\nتصمیم")]
    n = len(steps); w = 14.4; gap = 2.0
    for i, (k, t, d) in enumerate(steps):
        x = 98 - w - i * (w + gap)
        ax.add_patch(Rectangle((x, 52), w, 36, fc="white", ec=NAVY, lw=1.2, zorder=2))
        ax.add_patch(Rectangle((x, 76), w, 12, fc=NAVY, ec=NAVY, zorder=3))
        ax.text(x + w / 2, 82, t, ha="center", va="center", color="white", fontsize=10.5, fontweight="bold", zorder=4)
        ax.text(x + w / 2, 63, d, ha="center", va="center", fontsize=9.5, linespacing=1.35, zorder=4)
        if i < n - 1:
            arrow(ax, x - 0.1, 70, x - gap + 0.1, 70, ms=9)
    ax.add_patch(Rectangle((2, 28), 96, 17, fc=PALE, ec=LGREY))
    ax.text(97, 39, "لایهٔ شواهد", ha="right", va="center", fontsize=11, fontweight="bold", color=NAVY)
    ax.text(97, 32.5, "دادهٔ بین‌المللی، دادهٔ رسمی ایران، مصاحبه، پیمایش بنگاهی، پنل کارشناسی", ha="right", va="center", fontsize=10)
    ax.add_patch(Rectangle((2, 5), 96, 17, fc="#F5F7FA", ec=LGREY))
    ax.text(97, 16, "لایهٔ کنترل کیفیت", ha="right", va="center", fontsize=11, fontweight="bold", color=NAVY)
    ax.text(97, 9.5, "ثبت منشأ، درجهٔ اطمینان، تحلیل حساسیت، ثبت فرض‌ها و خلأهای داده", ha="right", va="center", fontsize=10)
    for i in range(6):
        x = 98 - w / 2 - i * (w + gap)
        arrow(ax, x, 45.3, x, 51.6, color=GREY, lw=1.0, ms=8, ls="--")
    save(fig, "f04_model")


def f05_funnel():
    fig, ax = canvas(W, 3.7, (0, 100), (0, 100))
    stages = [("فهرست بلند", "۱۰ صنعت کاندیدا", 96, NAVY, "white"),
              ("غربال ورود", "۷ فیلتر ورود؛ ۹ صنعت ماند، ۱ صنعت کنار رفت", 82, STEEL, "white"),
              ("امتیازدهی چندمعیاره", "۱۰ معیار با وزن‌های مشخص؛ مجموع وزنی و روش تاپسیس", 68, SKY, "#111"),
              ("آزمون پایداری", "۵۰۰۰ تکرار تصادفی وزن‌ها", 54, PALE, "#111"),
              ("فهرست کوتاه", "۶ تا ۸ صنعت برای فاز دوم", 40, "#F5F7FA", "#111")]
    y = 88
    for t, d, w, fc, tc in stages:
        x = 50 - w / 2
        ax.add_patch(Rectangle((x, y - 11), w, 15, fc=fc, ec=NAVY, lw=0.9))
        ax.text(50, y - 1.5, t, ha="center", va="center", fontsize=11, fontweight="bold", color=tc)
        ax.text(50, y - 7.5, d, ha="center", va="center", fontsize=9.5, color=tc)
        y -= 17
    save(fig, "f05_funnel")


def f06_shocks():
    origins = ["تخریب مستقیم داراییِ فیزیکی", "قطع انرژی و خدمات شبکه‌ای", "تحریم و تحریم ثانویه", "قطع مسیرهای تجاری و لجستیک",
               "کمبود نهاده‌های وارداتی", "اختلال مالی و ارزی", "فرسایش سرمایهٔ انسانی", "ضعف نهادی و هماهنگی", "افت تقاضا و قدرت خرید"]
    ch = ["ظرفیت تولید", "تأمین نهاده", "بازار و تقاضا", "مالی و پرداخت"]
    M = np.array([[3, 2, 1, 1], [3, 3, 2, 1], [1, 3, 2, 3], [1, 3, 3, 2], [2, 3, 1, 2], [1, 2, 2, 3], [2, 1, 1, 1], [2, 2, 2, 2], [1, 1, 3, 2]])
    fig, ax = plt.subplots(figsize=(W, 3.9))
    cols = {1: "#E6ECF4", 2: "#9DB9D8", 3: "#3E6A9E"}
    for i in range(len(origins)):
        for j in range(len(ch)):
            v = M[i, j]
            ax.add_patch(Rectangle((j, len(origins) - 1 - i), 0.94, 0.9, fc=cols[v], ec="white"))
            ax.text(j + 0.47, len(origins) - 1 - i + 0.45, {1: "کم", 2: "متوسط", 3: "زیاد"}[v], ha="center", va="center", fontsize=9.5,
                    color="white" if v == 3 else "#111")
    ax.set_xlim(0, len(ch)); ax.set_ylim(0, len(origins))
    ax.set_xticks([j + 0.47 for j in range(len(ch))]); ax.set_xticklabels(ch, fontsize=10.5)
    ax.xaxis.tick_top(); ax.invert_xaxis()
    ax.set_yticks([len(origins) - 1 - i + 0.45 for i in range(len(origins))]); ax.set_yticklabels(origins, fontsize=10.5)
    ax.yaxis.tick_right()
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    save(fig, "f06_shocks")


def f07_partners():
    fig, ax = canvas(W, 4.2, (0, 100), (0, 100))
    box(ax, 36, 33, 28, 30, "ایران\nسبد شرکا\nو سبد صنایع", fc=NAVY, ec=NAVY, tc="white", bold=True, size=11)
    nodes = [(66, 66, "چین", "بازار بزرگ، تأمین‌کنندهٔ نهاده\nو سرمایه؛ نفوذ بالا", RED),
             (4, 66, "روسیه", "کریدور شمال جنوب،\nانرژی، غلات، فلزات", AMBER),
             (4, 6, "اسپانیا", "فناوری آب و انرژی‌های نو؛\nقید تحریم اروپا", STEEL),
             (66, 6, "عمان", "بندر، لجستیک و\nواسطه‌گری تجاری", GREEN)]
    for x, y, name, desc, col in nodes:
        ax.add_patch(Rectangle((x, y), 30, 28, fc="white", ec=col, lw=1.4))
        ax.add_patch(Rectangle((x, y + 20), 30, 8, fc=col, ec=col))
        ax.text(x + 15, y + 24, name, ha="center", va="center", color="white", fontsize=12, fontweight="bold")
        ax.text(x + 15, y + 10, desc, ha="center", va="center", fontsize=9.8, linespacing=1.3)
    for (x, y, *_), (sx, sy) in zip(nodes, [(62, 54), (38, 54), (38, 44), (62, 44)]):
        tx = x + 15; ty = y + (0 if y < 40 else 0)
        arrow(ax, sx, sy, tx + (-6 if tx > 50 else 6), y + (0 if y < 40 else 0) + (28 if y < 40 else 0), color=GREY, lw=1.2, style="<|-|>", ms=9)
    ax.text(50, 98, "عمق تحلیل: چین عمیق؛ سه شریک دیگر سبک‌تر", ha="center", fontsize=10.5, color=GREY)
    save(fig, "f07_partners")


def f08_regulation():
    fig, ax = canvas(W, 4.4, (0, 100), (0, 100))
    box(ax, 34, 86, 32, 11, "کالا یا خدمت با شوک قیمتی", fc=NAVY, ec=NAVY, tc="white", bold=True, size=11)
    q = [(34, 66, 32, 11, "آیا شوک از منشأ خارجی\nیا لجستیکی است؟"), (34, 46, 32, 11, "آیا کالا برای معیشت یا\nزنجیرهٔ صنعتی حیاتی است؟"),
         (34, 26, 32, 11, "آیا ابزار هدفمند و\nقابل‌خروج وجود دارد؟")]
    for x, y, w, h, t in q:
        box(ax, x, y, w, h, t, fc=PALE, ec=NAVY, size=10)
    arrow(ax, 50, 86, 50, 77.3)
    arrow(ax, 50, 66, 50, 57.3); arrow(ax, 50, 46, 50, 37.3)
    outs = [(2, 66, "پژوهش و پایش:\nمداخله موجه نیست"), (2, 46, "پایش قیمت و دادهٔ\nپیش‌هشدار"), (2, 26, "ورود پژوهشی\nمحدود با آزمایش"),
            (2, 4, "ورود به آزمایشگاه سیاستی؛\nطراحی با خروج مشخص")]
    for x, y, t in outs[:3]:
        box(ax, x, y, 26, 11, t, fc="white", ec=GREY, size=9.8)
    box(ax, 2, 4, 26, 13, outs[3][2], fc="white", ec=GREEN, size=9.8, lw=1.6)
    for y in (71.5, 51.5, 31.5):
        pass
    arrow(ax, 33.7, 71.5, 28.3, 71.5, color=GREY); ax.text(31, 74, "خیر", ha="center", fontsize=9, color=GREY)
    arrow(ax, 33.7, 51.5, 28.3, 51.5, color=GREY); ax.text(31, 54, "خیر", ha="center", fontsize=9, color=GREY)
    arrow(ax, 33.7, 31.5, 28.3, 31.5, color=GREY); ax.text(31, 34, "خیر", ha="center", fontsize=9, color=GREY)
    arrow(ax, 50, 26, 50, 12, color=GREEN, lw=1.6); ax.text(52, 19, "بله", ha="left", fontsize=9, color=GREEN)
    arrow(ax, 50, 12, 28.3, 10.5, color=GREEN, lw=1.6)
    ax.text(97, 8, "نقش اندیشکده: پژوهش و ارزیابی", ha="right", fontsize=10, color=GREY)
    save(fig, "f08_regulation")


def f09_evidence():
    fig, ax = canvas(W, 3.9, (0, 100), (0, 100))
    src = ["دادهٔ بین‌المللی\nتجارت، پیچیدگی\nو شاخص‌های جهانی", "دادهٔ رسمی ایران\nگمرک، آمار صنعتی\nو بانک مرکزی", "دادهٔ میدانی\nمصاحبه، پیمایش\nو پنل"]
    for i, t in enumerate(src):
        box(ax, 70, 68 - i * 27, 28, 23, t, fc="white", ec=STEEL, size=10)
    box(ax, 38, 34, 22, 32, "بانک داده\nواحد‌شده\nو مستند", fc=NAVY, ec=NAVY, tc="white", bold=True, size=11)
    for i in range(3):
        arrow(ax, 69.7, 80 - i * 27, 60.3, 60 - i * 10, color=GREY, lw=1.1, ms=9)
    outs = ["نظام شاخص‌ها", "ماتریس صنعت و کشور", "آزمون‌های سیاستی"]
    for i, t in enumerate(outs):
        box(ax, 2, 70 - i * 27, 26, 20, t, fc=PALE, ec=NAVY, size=10.5)
        arrow(ax, 37.7, 60 - i * 10, 28.3, 80 - i * 27, color=GREY, lw=1.1, ms=9)
    ax.text(50, 92, "ثبت منشأ و درجهٔ اطمینان برای هر مشاهده", ha="center", fontsize=10, color=GREY)
    ax.text(50, 3, "خلأ داده ثبت می‌شود و جایگزین حدس نمی‌شود", ha="center", fontsize=10, color=RED)
    save(fig, "f09_evidence")


def f10_field():
    fig, ax = canvas(W, 3.3, (0, 100), (0, 100))
    rows = [("۸۰", "مصاحبهٔ نیمه‌ساختاریافته", "سیاست‌گذار، بنگاه، تشکل، بانک و گمرک", 96),
            ("۱۵۰ تا ۲۰۰", "بنگاه در پیمایش", "نمونهٔ هدفمند در صنایع فهرست کوتاه", 80),
            ("۶ تا ۸", "پنل کارشناسی", "اعتبارسنجی امتیازها و سناریوها", 64),
            ("۴ تا ۶", "پهنهٔ استانی", "پوشش تفاوت‌های جغرافیایی و صنعتی", 48)]
    for i, (n, t, d, w) in enumerate(rows):
        y = 78 - i * 23
        x = 98 - w
        ax.add_patch(Rectangle((x, y), w, 18, fc=[NAVY, STEEL, SKY, PALE][i], ec=NAVY, lw=0.8))
        tc = "white" if i < 2 else "#111"
        ax.text(98 - 2, y + 11, f"{n} {t}", ha="right", va="center", fontsize=11.5, fontweight="bold", color=tc)
        ax.text(98 - 2, y + 4.5, d, ha="right", va="center", fontsize=9.8, color=tc)
    save(fig, "f10_field")


def f11_governance():
    fig, ax = canvas(W, 3.5, (0, 100), (0, 100))
    steps = [("گردآوری", 50, 84), ("اعتبارسنجی", 82, 58), ("مستندسازی", 74, 24), ("ممیزی", 26, 24), ("انتشار و نسخه‌بندی", 18, 58)]
    steps = [("گردآوری", 50, 80), ("اعتبارسنجی", 80, 56), ("مستندسازی", 68, 22), ("ممیزی", 32, 22), ("انتشار و نسخه‌بندی", 20, 56)]
    for t, x, y in steps:
        box(ax, x - 13, y - 7, 26, 14, t, fc=PALE, ec=NAVY, size=10.5, bold=True)
    order = [0, 1, 2, 3, 4, 0]
    pts = [(steps[i][1], steps[i][2]) for i in order]
    for (x1, y1), (x2, y2) in zip(pts[:-1], pts[1:]):
        dx, dy = x2 - x1, y2 - y1
        d = (dx ** 2 + dy ** 2) ** 0.5
        arrow(ax, x1 + dx / d * 13.5, y1 + dy / d * 8, x2 - dx / d * 13.5, y2 - dy / d * 8, color=STEEL, ms=10, rad=-0.15)
    ax.text(50, 50, "چرخهٔ حکمرانی\nدادهٔ پروژه", ha="center", va="center", fontsize=11.5, fontweight="bold", color=NAVY, linespacing=1.3)
    ax.text(50, 4, "هر انتشار با شناسنامهٔ منشأ، اشکال شناخته‌شده و فهرست خلأها همراه است", ha="center", fontsize=9.8, color=GREY)
    save(fig, "f11_governance")


def f12_gantt():
    fig, ax = plt.subplots(figsize=(W, 3.5))
    tasks = [("گام ۱: چارچوب مفهومی و تحلیلی", 0, 2), ("گام ۲: بانک داده، مصاحبه و آغاز پیمایش", 1, 3),
             ("گام ۳: تحلیل صنعت و پهنه، کار میدانی، پنل‌ها", 3, 3), ("گام ۴: داشبورد، ابزارها و آزمون مالی", 5, 3),
             ("گام ۵: الگوی حکمرانی، راهبرد، سه آزمایش و گزارش‌ها", 7, 3)]
    cols = [NAVY, STEEL, SKY, "#B5C9E0", PALE]
    for i, (t, s, d) in enumerate(tasks):
        ax.barh(i, d, left=s, color=cols[i], edgecolor=NAVY, height=0.55, lw=0.8)
    ax.set_yticks(range(len(tasks))); ax.set_yticklabels([t for t, _, _ in tasks], fontsize=10)
    ax.set_xlim(0, 10.9); ax.set_xticks(range(0, 11, 2))
    ax.xaxis.set_major_formatter(plt.FuncFormatter(fa_fmt()))
    ax.set_xlabel("ماه از آغاز قرارداد", fontsize=10.5)
    ax.invert_yaxis(); ax.invert_xaxis(); ax.yaxis.tick_right(); ax.spines["right"].set_visible(True); ax.spines["left"].set_visible(False)
    for m, lab in ((2, "دروازهٔ ۱"), (6, "دروازهٔ ۲"), (10, "دروازهٔ ۳")):
        ax.axvline(m, color=RED, ls="--", lw=1.0)
        ax.text(m, -0.75, lab, ha="center", fontsize=9.5, color=RED)
    ax.set_ylim(len(tasks) - 0.4, -1.0)
    save(fig, "f12_gantt")


def f13_risk():
    risks = [("ناکامی در دسترسی به داده گمرکی و بنگاهی", 4.2, 4.3), ("تغییر وضعیت جنگ و فرض‌های سناریو", 4.0, 3.8),
             ("شکست یا سوگیری نمونه در پیمایش", 3.0, 3.4), ("تحریم ثانویه و محدودیت همکاری", 3.4, 4.0),
             ("ناسازگاری منابع آماری", 4.3, 2.8), ("خستگی مصاحبه‌شوندگان و ریزش", 2.7, 2.4),
             ("فشار برای نتیجهٔ زودهنگام", 2.2, 3.2), ("ضعف توان اجرای سیاست در دولت", 2.0, 4.2)]
    fig, ax = plt.subplots(figsize=(W, 3.9))
    for a, b, c in ((0.5, 0.5, "#EAF3EE"), (0.5, 3, "#FFF4E0"), (3, 0.5, "#FFF4E0"), (3, 3, "#F7E3E1")):
        ax.add_patch(Rectangle((a, b), 2.5, 2.5, fc=c, ec="white", zorder=0))
    for i, (t, l, im) in enumerate(risks, 1):
        ax.scatter(l, im, s=230, color=NAVY, zorder=3)
        ax.text(l, im, fa(i), ha="center", va="center", color="white", fontsize=10, zorder=4)
    ax.set_xlim(0.5, 5.5); ax.set_ylim(0.5, 5.5)
    ax.set_xticks([1, 3, 5]); ax.set_xticklabels(["کم", "متوسط", "زیاد"]); ax.set_yticks([1, 3, 5]); ax.set_yticklabels(["کم", "متوسط", "زیاد"])
    ax.set_xlabel("احتمال", fontsize=10.5); ax.set_ylabel("اثر بر کیفیت خروجی", fontsize=10.5)
    ax.invert_xaxis(); ax.yaxis.tick_right(); ax.yaxis.set_label_position("right")
    ax.spines["right"].set_visible(True); ax.spines["left"].set_visible(False)
    ax.grid(False)
    save(fig, "f13_risk")
    return risks


if __name__ == "__main__":
    for fn in (f01_logic, f02_states, f03_theory, f04_model, f05_funnel, f06_shocks, f07_partners, f08_regulation, f09_evidence, f10_field,
               f11_governance, f12_gantt, f13_risk, f16_scope):
        fn()
