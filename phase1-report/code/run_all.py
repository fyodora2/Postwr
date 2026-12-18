"""Reproduce everything: data -> analysis -> figures -> report -> checks.  Usage: python3 -I code/run_all.py"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for s in ["01_build_data.py", "02_analysis.py", "03_figures.py", "05_build_benchmark.py", "04_build_report.py", "check_report.py"]:
    print("==>", s)
    r = subprocess.run([sys.executable, "-I", str(HERE / s)])
    if r.returncode != 0:
        sys.exit(f"{s} failed with code {r.returncode}")
print("all steps passed")
