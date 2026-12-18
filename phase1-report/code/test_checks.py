"""Failure controls for check_report.py: each planted fault MUST make the gate fail for the stated reason; the clean tree MUST pass."""
import shutil, subprocess, sys, tempfile, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
def run(tree):
    r = subprocess.run([sys.executable, "-I", str(tree / "code" / "check_report.py")], capture_output=True, text=True)
    return r.returncode, r.stdout
def clone():
    d = Path(tempfile.mkdtemp()) / "t"
    shutil.copytree(ROOT, d, ignore=shutil.ignore_patterns(".git", "*.zip"))
    return d
faults = {
 "dangling benchmark reference": (lambda d: (d/"chapters"/"12-درس‌های-تطبیقی-و-طبقه‌بندی-شوک.md").write_text((d/"chapters"/"12-درس‌های-تطبیقی-و-طبقه‌بندی-شوک.md").read_text(encoding="utf8")+"\n[B-99]\n", encoding="utf8"), "benchmark references without catalogue entry"),
 "wrong criteria tally": (lambda d: (d/"chapters"/"14-بنچمارک-و-خودارزیابی.md").write_text((d/"chapters"/"14-بنچمارک-و-خودارزیابی.md").read_text(encoding="utf8").replace("۷ معیار از ابتدا کامل","۹ معیار از ابتدا کامل"), encoding="utf8"), "tally sentence"),
 "HHI tampered": (lambda d: (d/"data"/"scenario_simulation.csv").write_text(re.sub(r"5149\.9\d*", "4000", (d/"data"/"scenario_simulation.csv").read_text(encoding="utf8")), encoding="utf8"), "HHI mismatch"),
 "prompt leakage in text": (lambda d: (d/"volume1"/"01-کلیات-و-صورت‌بندی-مسئله.md").write_text((d/"volume1"/"01-کلیات-و-صورت‌بندی-مسئله.md").read_text(encoding="utf8")+"\n\nمطابق پرامپت ارائه‌شده این بخش تدوین شد.\n", encoding="utf8"), "prompt/process leakage"),
 "short paragraph in volume II": (lambda d: (d/"volume2"/"01-راهبرد-شواهد.md").write_text((d/"volume2"/"01-راهبرد-شواهد.md").read_text(encoding="utf8")+"\n\nاین پاراگراف عمداً کوتاه است و باید رد شود.\n", encoding="utf8"), "paragraph-length violations"),
 "dangling evidence citation": (lambda d: (d/"report.md").write_text((d/"report.md").read_text(encoding="utf8").replace("# پیوست — ثبت منابع","[S-999]\n\n# پیوست — ثبت منابع",1), encoding="utf8"), "citations without evidence card"),
}
ok = True
d = clone(); code, out = run(d)
print("clean tree exit:", code); ok &= (code == 0)
for name, (mut, needle) in faults.items():
    d = clone(); mut(d); code, out = run(d)
    hit = code != 0 and needle in out
    print(f"fault '{name}': exit={code}, expected message present={needle in out}"); ok &= hit
sys.exit(0 if ok else 1)
