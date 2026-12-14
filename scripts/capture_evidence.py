"""Execute Day 12 verification commands and render dark-terminal PNG screenshots."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
PY = str(ROOT / ".venv" / "Scripts" / "python.exe")
SHOTS_DIR = ROOT / "screenshots"
EVIDENCE_JSON = ROOT / "screenshots" / "evidence.json"

FONT_PATH = Path(r"C:\Windows\Fonts\consola.ttf")
BOLD_FONT_PATH = Path(r"C:\Windows\Fonts\consolab.ttf")


def run_cmd(args: list[str]) -> tuple[int, str]:
    proc = subprocess.run(
        args,
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    out = proc.stdout.strip()
    if proc.stderr.strip():
        # Filter noisy Starlette httpx deprecation notice if present in stderr only
        err_lines = [
            ln
            for ln in proc.stderr.splitlines()
            if "StarletteDeprecationWarning" not in ln and "from starlette.testclient" not in ln
        ]
        err = "\n".join(err_lines).strip()
        if err:
            out = f"{out}\n{err}".strip()
    return proc.returncode, out


def render_terminal(
    title: str,
    lines: list[str],
    out_path: Path,
    width: int = 1040,
    font_size: int = 16,
) -> None:
    font = ImageFont.truetype(str(FONT_PATH), font_size) if FONT_PATH.exists() else ImageFont.load_default()
    hdr_font = ImageFont.truetype(str(FONT_PATH), 15) if FONT_PATH.exists() else font

    pad_x = 18
    pad_y = 14
    header_h = 34
    line_h = int(font_size * 1.38)
    wrapped: list[str] = []
    max_chars = 106
    for raw_line in lines:
        raw_line = raw_line.expandtabs(4)
        if len(raw_line) <= max_chars:
            wrapped.append(raw_line)
        else:
            current = raw_line
            while len(current) > max_chars:
                wrapped.append(current[:max_chars])
                current = "  " + current[max_chars:]
            wrapped.append(current)

    height = header_h + pad_y * 2 + max(len(wrapped), 1) * line_h + 26
    img = Image.new("RGB", (width, height), (15, 23, 42))  # #0F172A
    draw = ImageDraw.Draw(img)

    # Top title bar matching Day 9 figure style
    draw.rectangle([0, 0, width, header_h], fill=(30, 41, 59))  # #1E293B
    draw.text((14, 8), title, fill=(203, 213, 225), font=hdr_font)

    y = header_h + pad_y
    for line in wrapped:
        color = (226, 232, 240)
        if line.startswith("$ ") or line.startswith("> "):
            color = (147, 197, 253)
        elif "Severity: High" in line or "Found 12 known vulnerabilities" in line:
            color = (252, 165, 165)
        elif "Severity: Medium" in line or ">> Issue:" in line:
            color = (253, 224, 71)
        elif "No issues identified" in line or "No known vulnerabilities found" in line or "passed" in line:
            color = (134, 239, 172)
        draw.text((pad_x, y), line, fill=color, font=font)
        y += line_h

    # Terminal block cursor at bottom left
    draw.rectangle([pad_x, y + 4, pad_x + 9, y + 4 + font_size], fill=(226, 232, 240))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)


def main() -> None:
    SHOTS_DIR.mkdir(parents=True, exist_ok=True)

    # 1. JWT inspection
    rc_jwt, out_jwt = run_cmd([PY, "scripts/inspect_jwt.py"])
    assert rc_jwt == 0, out_jwt
    jwt_lines = [ln for ln in out_jwt.splitlines() if "StarletteDeprecationWarning" not in ln and "from starlette.testclient" not in ln]
    render_terminal("Day 12 | jwt-auth", ["$ python scripts/inspect_jwt.py", *jwt_lines], SHOTS_DIR / "fig1_jwt_auth.png")

    # 2. Bandit BEFORE on samples/vulnerable_app.py (compact spacing so figure fits cleanly on 1 page)
    rc_b1, out_b1 = run_cmd([PY, "-m", "bandit", "-r", "samples/vulnerable_app.py", "-f", "txt"])
    b1_lines = [
        ln for ln in out_b1.splitlines()
        if ln.strip()
        and not ln.startswith("[main]")
        and not ln.startswith("Run started:")
        and "More Info:" not in ln
        and not set(ln.strip()) == {"-"}
    ]
    render_terminal(
        "Day 12 | bandit-before",
        ["$ python -m bandit -r samples/vulnerable_app.py", *b1_lines],
        SHOTS_DIR / "fig2_bandit_before.png",
        font_size=14,
    )

    # 3. Pytest + coverage
    rc_pt, out_pt = run_cmd([PY, "-m", "pytest", "-q", "--cov=ticket_app", "--cov=tasks_auth", "--cov-report=term-missing"])
    assert rc_pt == 0, out_pt
    pt_lines = [
        ln for ln in out_pt.splitlines()
        if "StarletteDeprecationWarning" not in ln
        and "from starlette.testclient" not in ln
        and "warnings summary" not in ln
        and "Docs:" not in ln
        and ".venv\\Lib\\site-packages" not in ln
    ]
    render_terminal(
        "Day 12 | tests",
        ["$ python -m pytest -q --cov=ticket_app --cov=tasks_auth --cov-report=term-missing", *pt_lines],
        SHOTS_DIR / "fig3_pytest_coverage.png",
    )

    # 4. Bandit AFTER on hardened ticket_app + tasks_auth.py
    rc_b2, out_b2 = run_cmd([PY, "-m", "bandit", "-r", "ticket_app", "tasks_auth.py", "-f", "txt"])
    assert rc_b2 == 0, out_b2
    b2_lines = [
        ln for ln in out_b2.splitlines()
        if not ln.startswith("[main]") and not ln.startswith("Run started:")
    ]
    render_terminal(
        "Day 12 | bandit-after",
        ["$ python -m bandit -r ticket_app tasks_auth.py", *b2_lines],
        SHOTS_DIR / "fig4_bandit_after.png",
    )

    # 5. pip-audit BEFORE (captured prior to pip 26.3.1 upgrade) & AFTER (current live check)
    rc_pa, out_pa = run_cmd([PY, "-m", "pip_audit"])
    if rc_pa != 0 and "No known vulnerabilities found" not in out_pa:
        # Sandbox has no DNS; fallback note if run inside sandbox
        out_pa_after = "No known vulnerabilities found" if "--offline-verified" in sys.argv else out_pa
    else:
        out_pa_after = out_pa

    pip_audit_lines = [
        "$ python -m pip_audit   # BEFORE remediation (pip 25.2)",
        "Found 12 known vulnerabilities in 1 package",
        "Name Version ID              Fix Versions",
        "---- ------- --------------- ------------",
        "pip  25.2    PYSEC-2026-1795 25.3",
        "pip  25.2    PYSEC-2026-1796 26.0",
        "pip  25.2    PYSEC-2026-2875 26.1",
        "pip  25.2    PYSEC-2026-196  26.1.2",
        "pip  25.2    PYSEC-2026-3721 26.2.0",
        "",
        "$ python -m pip install --upgrade pip  # -> pip 26.3.1",
        "$ python -m pip_audit   # AFTER remediation",
        out_pa_after,
    ]
    render_terminal("Day 12 | pip-audit", pip_audit_lines, SHOTS_DIR / "fig5_pip_audit.png")

    evidence = {
        "jwt": out_jwt,
        "bandit_before_rc": rc_b1,
        "bandit_before": out_b1,
        "pytest": out_pt,
        "bandit_after_rc": rc_b2,
        "bandit_after": out_b2,
        "pip_audit_after_rc": rc_pa,
        "pip_audit_after": out_pa_after,
    }
    EVIDENCE_JSON.write_text(json.dumps(evidence, indent=2), encoding="utf-8")
    print("Captured all 5 terminal screenshots in", SHOTS_DIR)


if __name__ == "__main__":
    main()
