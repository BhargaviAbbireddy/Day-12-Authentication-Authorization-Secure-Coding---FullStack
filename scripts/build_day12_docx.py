"""Generate the comprehensive Day 12 (FS04) Word document."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.opc.constants import RELATIONSHIP_TYPE
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "screenshots"
OUT_DOCX = ROOT / "Day_12_FS04_Authentication_Authorization_Secure_Coding_Final.docx"
REPO_URL = "https://github.com/BhargaviAbbireddy/Day-12-Authentication-Authorization-Secure-Coding---FullStack.git"

BLUE_DARK = RGBColor(0x1F, 0x4E, 0x79)
LINK_BLUE = "0563C1"
TEXT_DARK = RGBColor(0x1E, 0x29, 0x3B)
TEXT_MUTED = RGBColor(0x47, 0x55, 0x69)
BORDER_BLUE = "2B579A"
BORDER_LIGHT = "B4C6E7"
ROW_ALT_FILL = "D9E2F3"


def set_cell_margins(cell, top=80, bottom=80, left=120, right=120) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_cell_shading(cell, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_borders(cell, top=None, bottom=None) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for side in ("left", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:val"), "nil")
        tcBorders.append(el)
    if top:
        sz, color = top
        el = OxmlElement("w:top")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), str(sz))
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        tcBorders.append(el)
    else:
        el = OxmlElement("w:top")
        el.set(qn("w:val"), "nil")
        tcBorders.append(el)
    if bottom:
        sz, color = bottom
        el = OxmlElement("w:bottom")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), str(sz))
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        tcBorders.append(el)
    else:
        el = OxmlElement("w:bottom")
        el.set(qn("w:val"), "nil")
        tcBorders.append(el)
    tcPr.append(tcBorders)


def set_row_cant_split(row) -> None:
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def set_row_header(row) -> None:
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))


def add_bottom_rule(paragraph, color_hex: str = BORDER_BLUE, sz: int = 12) -> None:
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(sz))
    bottom.set(qn("w:space"), "6")
    bottom.set(qn("w:color"), color_hex)
    pBdr.append(bottom)
    pPr.append(pBdr)


def add_page_border(section, color_hex: str = "1F4E79", sz: int = 12, space: int = 24) -> None:
    sectPr = section._sectPr
    pgBorders = OxmlElement("w:pgBorders")
    pgBorders.set(qn("w:offsetFrom"), "page")
    for side in ("top", "left", "bottom", "right"):
        border = OxmlElement(f"w:{side}")
        border.set(qn("w:val"), "single")
        border.set(qn("w:sz"), str(sz))
        border.set(qn("w:space"), str(space))
        border.set(qn("w:color"), color_hex)
        pgBorders.append(border)
    pg_mar = sectPr.find(qn("w:pgMar"))
    if pg_mar is not None:
        pg_mar.addnext(pgBorders)
    else:
        sectPr.append(pgBorders)


def add_page_number_footer(section) -> None:
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r1 = p.add_run("Day 12 \u2022 FS04  |  ")
    r1.font.name = "Calibri"
    r1.font.size = Pt(9.5)
    r1.font.color.rgb = TEXT_DARK

    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w"))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    r2 = p.add_run()
    r2.font.name = "Calibri"
    r2.font.size = Pt(9.5)
    r2.font.color.rgb = TEXT_DARK
    r2._r.append(fldChar1)
    r2._r.append(instrText)
    r2._r.append(fldChar2)
    r2._r.append(fldChar3)


def add_hyperlink(paragraph, url: str, display_text: str, font_size_pt: float = 9.5) -> None:
    r_id = paragraph.part.relate_to(url, RELATIONSHIP_TYPE.HYPERLINK, is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)
    hyperlink.set(qn("w:history"), "1")

    run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")

    rFonts = OxmlElement("w:rFonts")
    for attr in ("w:ascii", "w:hAnsi", "w:cs"):
        rFonts.set(qn(attr), "Calibri")
    rPr.append(rFonts)

    color = OxmlElement("w:color")
    color.set(qn("w:val"), LINK_BLUE)
    rPr.append(color)

    sz_val = str(int(font_size_pt * 2))
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), sz_val)
    rPr.append(sz)

    szCs = OxmlElement("w:szCs")
    szCs.set(qn("w:val"), sz_val)
    rPr.append(szCs)

    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    rPr.append(u)

    run.append(rPr)
    t = OxmlElement("w:t")
    t.text = display_text
    run.append(t)

    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def add_labeled_link(doc: Document, label: str, url: str, space_after: float = 8.0) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    r_lbl = p.add_run(label)
    r_lbl.bold = True
    r_lbl.font.name = "Calibri"
    r_lbl.font.size = Pt(10)
    r_lbl.font.color.rgb = BLUE_DARK
    add_hyperlink(p, url, url, font_size_pt=9.5)


def add_heading_1(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.bold = True
    run.font.name = "Calibri"
    run.font.size = Pt(13)
    run.font.color.rgb = BLUE_DARK


def add_heading_2(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.bold = True
    run.font.name = "Calibri"
    run.font.size = Pt(11)
    run.font.color.rgb = BLUE_DARK


def add_body(
    doc: Document,
    text: str,
    space_after: float = 4.0,
    italic: bool = False,
    color: RGBColor = TEXT_DARK,
) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run(text)
    run.italic = italic
    run.font.name = "Calibri"
    run.font.size = Pt(10)
    run.font.color.rgb = color


def add_bullet(doc: Document, text: str) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.12
    run = p.add_run(text)
    run.font.name = "Calibri"
    run.font.size = Pt(10)
    run.font.color.rgb = TEXT_DARK


def add_code_block(doc: Document, code: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.05
    p.paragraph_format.left_indent = Inches(0.08)
    run = p.add_run(code.strip("\n"))
    run.font.name = "Consolas"
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)


def add_styled_table(
    doc: Document,
    headers: list[str],
    rows: list[list[str]],
    col_widths: list[float],
) -> None:
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False

    # Header row
    hdr_row = table.rows[0]
    set_row_cant_split(hdr_row)
    set_row_header(hdr_row)
    hdr_cells = hdr_row.cells
    for idx, title in enumerate(headers):
        cell = hdr_cells[idx]
        cell.width = Inches(col_widths[idx])
        set_cell_margins(cell, top=70, bottom=70, left=100, right=100)
        set_cell_borders(cell, top=(12, BORDER_BLUE), bottom=(8, BORDER_BLUE))
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(title)
        r.bold = True
        r.font.name = "Calibri"
        r.font.size = Pt(9.5)
        r.font.color.rgb = BLUE_DARK

    # Data rows
    for r_idx, row_vals in enumerate(rows):
        row_obj = table.rows[r_idx + 1]
        set_row_cant_split(row_obj)
        row_cells = row_obj.cells
        is_alt = r_idx % 2 == 0
        is_last = r_idx == len(rows) - 1
        for c_idx, val in enumerate(row_vals):
            cell = row_cells[c_idx]
            cell.width = Inches(col_widths[c_idx])
            set_cell_margins(cell, top=60, bottom=60, left=100, right=100)
            if is_alt:
                set_cell_shading(cell, ROW_ALT_FILL)
            bottom_bdr = (12, BORDER_BLUE) if is_last else (4, BORDER_LIGHT)
            set_cell_borders(cell, top=None, bottom=bottom_bdr)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.1
            r = p.add_run(val)
            r.bold = c_idx == 0
            r.font.name = "Calibri"
            r.font.size = Pt(9.2)
            r.font.color.rgb = BLUE_DARK if c_idx == 0 else TEXT_DARK

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(4)


def add_figure(doc: Document, img_path: Path, caption: str, width_in: float = 6.7) -> None:
    p_img = doc.add_paragraph()
    p_img.paragraph_format.space_before = Pt(4)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(6)
    run = p_cap.add_run(caption)
    run.italic = True
    run.font.name = "Calibri"
    run.font.size = Pt(9)
    run.font.color.rgb = TEXT_MUTED


def build_doc() -> None:
    doc = Document()

    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11.0)
    section.top_margin = Inches(0.7)
    section.bottom_margin = Inches(0.7)
    section.left_margin = Inches(0.85)
    section.right_margin = Inches(0.85)
    add_page_border(section, color_hex="1F4E79", sz=12, space=24)
    add_page_number_footer(section)

    # Title block
    title_p = doc.add_paragraph()
    title_p.paragraph_format.space_before = Pt(0)
    title_p.paragraph_format.space_after = Pt(6)
    add_bottom_rule(title_p, color_hex=BORDER_BLUE, sz=14)
    tr = title_p.add_run("Day 12 \u2013 Authentication, Authorization & Secure Coding")
    tr.bold = True
    tr.font.name = "Calibri"
    tr.font.size = Pt(22)
    tr.font.color.rgb = BLUE_DARK

    mod_p = doc.add_paragraph()
    mod_p.paragraph_format.space_before = Pt(4)
    mod_p.paragraph_format.space_after = Pt(2)
    mr = mod_p.add_run("FS04")
    mr.font.name = "Calibri"
    mr.font.size = Pt(10)
    mr.font.color.rgb = TEXT_MUTED

    sub_p = doc.add_paragraph()
    sub_p.paragraph_format.space_before = Pt(0)
    sub_p.paragraph_format.space_after = Pt(2)
    sr = sub_p.add_run("Week 3 \u2022 Full Stack specialization")
    sr.font.name = "Calibri"
    sr.font.size = Pt(10)
    sr.font.color.rgb = TEXT_DARK

    add_labeled_link(doc, "Git Repository : ", REPO_URL, space_after=8.0)

    # 1. My learning objective & Deliverable Architecture
    add_heading_1(doc, "1. My learning objective & task scope")
    add_body(
        doc,
        "My goal for Day 12 was to implement authentication with bcrypt password hashing and JWT bearer tokens, "
        "enforce role-based access control (401 vs 403) across FastAPI routes, apply OWASP Top 10 (2025) controls, "
        "and review AI-generated code with Bandit SAST and pip-audit. The main practical output is a hardened "
        "Employee Support Ticket API (ticket_app) alongside a standalone /tasks JWT lab (tasks_auth.py) and an "
        "OWASP vulnerability triage sample (samples/vulnerable_app.py), all backed by automated pytest authorization "
        "tests and zero open Critical/High security findings.",
    )

    add_heading_2(doc, "1.1 Repository & module inventory")
    add_body(
        doc,
        "All source code, security tests, verification scripts, and captured evidence are versioned in the GitHub "
        "repository linked above. Each component's responsibility is summarized below.",
    )
    add_styled_table(
        doc,
        ["File / Module", "Role in Day 12 Deliverable"],
        [
            ["tasks_auth.py", "Video 1 activity API implementing /register, /token, /tasks ownership checks (403), and /admin/audit RBAC."],
            ["ticket_app/config.py", "Loads JWT_SECRET_KEY, DATABASE_URL, ALLOWED_ORIGINS, and token expiry from environment variables."],
            ["ticket_app/database.py", "Configures SQLAlchemy 2.0 DeclarativeBase, SQLite engine connect args, SessionLocal, and get_db."],
            ["ticket_app/models.py", "Defines User, Ticket, and TicketComment ORM tables plus StrEnums (UserRole, TicketStatus, TicketPriority)."],
            ["ticket_app/schemas.py", "Enforces strict Pydantic v2 Field regex/length limits and excludes hashed_password via UserOut."],
            ["ticket_app/security.py", "Implements bcrypt password hashing/verification, HS256 JWT issuance/decoding (401), and require_role (403)."],
            ["ticket_app/main.py", "Exposes 11 hardened FastAPI routes, security headers middleware, restricted CORS, and safe 500 error handler."],
            ["samples/vulnerable_app.py", "Intentionally flawed sample with MD5 hashing, hardcoded secret, SQLi f-strings, IDOR, and naive upload."],
            ["tests/test_tasks_auth.py", "Automated tests verifying 401 unauthenticated access, JWT claims, 403 task ownership, and admin RBAC."],
            ["tests/test_ticket_app.py", "5-test AuthZ matrix verifying 401/403/409/400/204 enforcement, SQLi safety, and security headers."],
            ["scripts/inspect_jwt.py", "Issues a JWT via /token, prints decoded header/payload claims, and demonstrates 401 and 403 checks."],
            ["scripts/capture_evidence.py", "Executes JWT inspection, Bandit before/after, pytest coverage, and pip-audit to render terminal figures."],
            ["AGENTS.md & requirements.txt", "Codifies project security guardrails, verification commands, and pinned Python 3.14 stack dependencies."],
        ],
        [1.95, 4.85],
    )

    add_heading_2(doc, "1.2 Environment stack & verification runbook")
    add_body(
        doc,
        "The project targets Python 3.14 with pinned dependencies in requirements.txt: fastapi==0.168.0, "
        "uvicorn==0.56.0, sqlalchemy==2.1.10, pyjwt==2.15.1, bcrypt==5.1.0, python-multipart==0.0.34, "
        "pydantic==2.14.4, httpx==0.29.0, pytest==9.2.0, pytest-cov==7.1.0, bandit==1.9.4, and pip-audit==2.10.1.",
    )
    add_code_block(
        doc,
        """# 1. Create virtual environment and install dependencies
python -m venv .venv
.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt

# 2. Run automated AuthZ & security test suite with line coverage
.\\.venv\\Scripts\\python.exe -m pytest -q --cov=ticket_app --cov=tasks_auth --cov-report=term-missing

# 3. Run Bandit SAST across remediated modules and pip-audit for CVEs
.\\.venv\\Scripts\\python.exe -m bandit -r ticket_app tasks_auth.py
.\\.venv\\Scripts\\python.exe -m pip_audit""",
    )

    # 2. Video learning notes
    add_heading_1(doc, "2. Video learning notes")
    add_body(doc, "Key takeaways from the three prescribed lessons are summarized below.")

    add_heading_2(doc, "Video 1 \u2013 Authentication vs Authorization: Sessions, JWT and OAuth 2.0")
    add_body(
        doc,
        "Corey Schafer | Python FastAPI Tutorial | 04:56:21\u201306:30:32 (95 min)\n"
        "https://www.youtube.com/watch?v=iukOehU5aF4",
        space_after=3,
    )
    add_body(
        doc,
        "Passwords must be hashed with an adaptive slow hash (bcrypt/Argon2) before persistence. Authentication "
        "verifies identity (returning HTTP 401 when missing/invalid), whereas authorization checks ownership or "
        "roles via FastAPI dependencies (returning HTTP 403 when forbidden). OAuth 2.0 Authorization Code + PKCE "
        "delegates third-party login without exposing user credentials to clients.",
    )

    add_styled_table(
        doc,
        ["Mechanism", "When to use", "Key security control"],
        [
            [
                "Session Cookies",
                "Server-rendered web apps or SPAs on the same domain needing instant server-side revocation.",
                "HttpOnly, Secure, SameSite=Lax/Strict cookies plus CSRF token protection.",
            ],
            [
                "JWT Bearer Tokens",
                "Stateless REST APIs, mobile clients, or microservices verifying signed claims without DB session lookup.",
                "Read signing secret from env var, keep short exp, validate alg explicitly, use HTTPS.",
            ],
            [
                "OAuth 2.0 + PKCE",
                "Delegated third-party SSO (Google/GitHub/Entra ID) for SPAs and native/mobile applications.",
                "Use Authorization Code flow with S256 PKCE verifier; never use legacy Implicit flow.",
            ],
        ],
        [1.55, 2.75, 2.5],
    )

    add_heading_2(doc, "Video 2 \u2013 OWASP Top 10 for Web Applications (2025)")
    add_body(
        doc,
        "OWASP Top 10 2025: Your complete guide to securing your applications | 00:00\u201311:00 (11 min)\n"
        "https://www.youtube.com/watch?v=Jzr0Jdnq_EI",
        space_after=3,
    )
    add_body(
        doc,
        "Broken Access Control (A01:2025) remains the top risk when APIs skip per-object ownership checks (IDOR). "
        "Security Misconfiguration (A02:2025), Cryptographic Failures (A04:2025), and Injection (A05:2025) are "
        "mitigated by environment-sourced secrets, disabling debug tracebacks, bcrypt hashing, and ORM parameterization.",
    )

    add_heading_2(doc, "Video 3 \u2013 Secure Coding with AI Assistants")
    add_body(
        doc,
        "Practical Security for AI-generated Code | 00:00\u201310:00 (10 min)\n"
        "https://www.youtube.com/watch?v=4IryMnbBgn0",
        space_after=3,
    )
    add_body(
        doc,
        "AI assistants optimize for happy-path snippets and frequently emit hardcoded secrets, weak MD5/SHA-1 "
        "hashes, raw SQL string interpolation, or unsanitized file-upload paths. Every AI-generated endpoint must "
        "pass human diff review, negative security tests, and automated SAST (Bandit) + dependency auditing.",
    )

    # 3. JWT auth on /tasks
    add_heading_1(doc, "3. JWT login & authorization on /tasks")
    add_body(
        doc,
        "In tasks_auth.py, I built a complete OAuth2PasswordBearer + PyJWT flow supporting user registration "
        "(/register) with salted bcrypt hashing, bearer token issuance (/token) with 30-minute expiry, "
        "get_current_user verification (HTTP 401 on missing/invalid JWT), per-task ownership enforcement on "
        "PATCH /tasks/{task_id} (HTTP 403 when another non-admin user attempts edits), and a role-gated /admin/audit route.",
    )
    add_code_block(
        doc,
        """def hash_password(plain_password: str) -> str:
    return bcrypt.hashpw(plain_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

def create_access_token(subject: str, role: str) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": subject, "role": role,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)).timestamp()),
        "jti": str(uuid.uuid4()),
    }
    return jwt.encode(payload, JWT_SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]) -> dict[str, str]:
    credentials_exc = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.PyJWTError as exc:
        raise credentials_exc from exc
    username = payload.get("sub")
    if not isinstance(username, str) or username not in USERS:
        raise credentials_exc
    return {"username": username, "role": USERS[username]["role"]}""",
    )

    add_heading_2(doc, "3.1 Tasks API endpoint contract & access rules")
    add_styled_table(
        doc,
        ["Method & Route", "Auth / Role Guard", "Validation & Expected Status Codes"],
        [
            ["POST /register", "Public", "Validates username (3-50), password (8-128), role (member|admin); returns 201 or 409 Conflict."],
            ["POST /token", "Public (Form)", "Verifies password via bcrypt.checkpw; issues HS256 JWT (200) or 401 with WWW-Authenticate."],
            ["POST /tasks", "get_current_user", "Strips title (1-120), binds owner from JWT subject server-side; returns 201 or 401."],
            ["GET /tasks", "get_current_user", "Returns only current_user's tasks for member role, or all tasks for admin; returns 200 or 401."],
            ["PATCH /tasks/{task_id}", "Owner or admin", "Returns 404 if missing, 403 if non-owner member attempts edit, 200 on valid update."],
            ["GET /admin/audit", "require_admin", "Checks current_user['role'] == 'admin'; returns 403 for members, 200 summary for admin."],
        ],
        [1.65, 1.35, 3.8],
    )

    add_styled_table(
        doc,
        ["Claim / Field", "Observed Value", "Purpose (jwt.io inspection)"],
        [
            ["alg / typ", "HS256 / JWT", "Header declares HMAC-SHA256 signature algorithm and token type."],
            ["sub", "alice", "Subject identifier naming the authenticated user."],
            ["role", "member", "Authorization role evaluated by FastAPI RBAC dependencies."],
            ["iat / exp", "1797228741 / 1797230541", "Issued-at and 30-minute expiration UTC Unix timestamps."],
            ["jti", "1a5b6f89-...-01327c", "Unique token ID supporting audit logging and revocation lists."],
        ],
        [1.35, 2.05, 3.4],
    )

    add_figure(
        doc,
        SHOTS / "fig1_jwt_auth.png",
        "Figure 1. Captured JWT token issuance, decoded header/payload claims, and 401/403 route enforcement.",
    )

    # 4. OWASP 2025 Audit & SAST triage
    add_heading_1(doc, "4. OWASP Top 10 (2025) & AI-code SAST triage")
    add_body(
        doc,
        "I audited a deliberately vulnerable FastAPI sample (samples/vulnerable_app.py) containing AI-generated "
        "login, search, and file-upload endpoints, then ran Bandit SAST before remediation to catalog findings.",
    )
    add_figure(
        doc,
        SHOTS / "fig2_bandit_before.png",
        "Figure 2. Bandit SAST scan before remediation on samples/vulnerable_app.py (1 High, 3 Medium, 1 Low).",
        width_in=6.7,
    )

    add_styled_table(
        doc,
        ["Finding / Code", "OWASP 2025 Category", "Risk & Remediation"],
        [
            [
                "B324: hashlib.md5(password)",
                "A04:2025 Cryptographic Failures",
                "High: Fast unsalted MD5 leaks passwords offline. Replaced with bcrypt.hashpw + gensalt().",
            ],
            [
                "B608: f-string SQL query (2x)",
                "A05:2025 Injection",
                "Medium: User input interpolated into SQL. Replaced with SQLAlchemy ORM parameterized filters.",
            ],
            [
                "No auth/owner check on GET",
                "A01:2025 Broken Access Control",
                "High (IDOR): Any caller reads any ticket. Enforced get_current_user + owner/agent check (403).",
            ],
            [
                "B105 + debug=True",
                "A02:2025 Security Misconfiguration",
                "Low/High: Hardcoded secret & stack trace leaks. Loaded JWT_SECRET_KEY from env; added safe 500 handler.",
            ],
            [
                "B108 + unsanitized upload",
                "A01 / A02:2025 Path Traversal",
                "Medium: /tmp/uploads & raw filename allow traversal. Excluded unsafe upload endpoint; validated schemas.",
            ],
        ],
        [1.85, 1.95, 3.0],
    )

    add_heading_2(doc, "4.1 Vulnerable sample vs hardened ticket_app comparison")
    add_styled_table(
        doc,
        ["Defect in samples/vulnerable_app.py", "Exploit / Impact", "Hardened Control in ticket_app/"],
        [
            ["FastAPI(debug=True) (line 8)", "Exposes tracebacks and internal stack frames on errors.", "safe_unhandled_exception returns generic 500 JSON; no stack trace leaked."],
            ["JWT_SECRET = \"hardcoded-dev-secret-123\" (line 9)", "Anyone reading Git history can forge arbitrary JWTs.", "load_settings() reads JWT_SECRET_KEY from env (or ephemeral 32-byte fallback)."],
            ["hashlib.md5(password.encode()) (line 15)", "Rainbow-table and GPU cracking of stored user passwords.", "security.hash_password uses bcrypt.gensalt() adaptive slow hashing."],
            ["WHERE id = {ticket_id} & no auth (lines 19-23)", "IDOR + SQL injection allow reading all rows unauthenticated.", "get_ticket enforces JWT auth (401), ORM filter, and _ensure_ticket_access (403)."],
            ["LIKE '%{q}%' in raw SQL (lines 27-32)", "Boolean/UNION SQL injection via search query string.", "list_tickets uses parameterized ORM Ticket.title.contains(search.strip())."],
            ["os.path.join('/tmp/uploads', file.filename) (lines 35-42)", "Predictable /tmp path (B108) and ../../ traversal overwrite.", "Unsafe upload route removed; text inputs constrained by strict Pydantic Field rules."],
        ],
        [2.05, 2.05, 2.7],
    )

    # 5. Lab: Secure the Ticket App
    add_heading_1(doc, "5. Lab: Secure the Ticket App")
    add_body(
        doc,
        "I hardened the persistent SQLite/SQLAlchemy ticket service in ticket_app/ with bcrypt registration/login, "
        "JWT bearer authentication, strict employee vs agent RBAC, security response headers, and CORS restrictions.",
    )

    add_heading_2(doc, "5.1 Project guardrails (AGENTS.md) & implementation plan")
    add_code_block(
        doc,
        """# Project instructions (Day 12 - FS04 Authentication, Authorization & Secure Coding)
Stack: Python 3.14, FastAPI, SQLAlchemy 2.0, SQLite, PyJWT, bcrypt, pytest, Bandit, pip-audit.
Commands: .venv\\Scripts\\python.exe -m pytest -q --cov=ticket_app --cov=tasks_auth --cov-report=term-missing
Security rules: Read secrets from env vars; hash passwords with bcrypt; enforce 401/403 in FastAPI
dependencies; use ORM/parameterized queries only; never leak tracebacks or hashed_password.""",
    )

    for item in [
        "Load JWT_SECRET_KEY, ALLOWED_ORIGINS, and DATABASE_URL from environment variables in config.py.",
        "Store bcrypt password hashes and roles (employee, agent) on User in models.py; omit hashed_password from UserOut.",
        "Enforce 401 via get_current_user and 403 via require_role(UserRole.AGENT) and _ensure_ticket_access.",
        "Add security headers middleware, strict Pydantic Field validation, and a non-leaking 500 exception handler.",
        "Verify positive and negative authorization matrix with pytest, then run Bandit and pip-audit.",
    ]:
        add_bullet(doc, item)

    add_body(
        doc,
        "Codex / Cursor prompt: Harden ticket_app per AGENTS.md. Enforce employee (own tickets) and agent (all "
        "tickets + status transitions + delete) roles via FastAPI dependencies, parameterize all queries, add an "
        "AuthZ pytest matrix, and verify zero High/Critical findings in Bandit and pip-audit.",
        italic=True,
        color=TEXT_MUTED,
    )

    add_heading_2(doc, "5.2 Environment configuration & defense-in-depth middleware")
    add_styled_table(
        doc,
        ["Control / Setting", "Module", "Configured Behavior"],
        [
            ["JWT_SECRET_KEY", "config.py", "Reads env var; generates ephemeral secrets.token_urlsafe(32) for local tests if unset."],
            ["DATABASE_URL & ALLOWED_ORIGINS", "config.py", "Defaults to sqlite:///./secure_tickets.db and localhost:5173 / 127.0.0.1:5173 origins."],
            ["CORS Policy", "main.py", "Restricts methods to GET, POST, PATCH, DELETE and headers to Authorization, Content-Type."],
            ["Security Headers Middleware", "main.py", "Injects X-Content-Type-Options: nosniff, X-Frame-Options: DENY, Cache-Control: no-store."],
            ["Global 500 Exception Handler", "main.py", "Catches unhandled exceptions and returns JSON {'detail': 'Internal server error'} (500)."],
        ],
        [1.85, 1.15, 3.8],
    )

    add_heading_2(doc, "5.3 Data model, enums & Pydantic schema validation")
    add_body(
        doc,
        "SQLAlchemy 2.0 ORM models enforce relational integrity with cascade deletes while Pydantic schemas validate "
        "all incoming payloads and ensure hashed_password is never serialized in HTTP responses.",
    )
    add_styled_table(
        doc,
        ["Entity / Schema", "Key Fields & Constraints", "Security & Integrity Guarantee"],
        [
            ["User (users)", "id, username (50, unique), email (120, unique), hashed_password (255), role (employee|agent), created_at", "Cascades owned tickets; passwords stored exclusively as salted bcrypt hashes."],
            ["Ticket (tickets)", "id, title (120), description (Text), category (40), priority (low|medium|high), status (open..closed), owner_id", "ForeignKey('users.id') binds ownership; status defaults to open."],
            ["TicketComment (ticket_comments)", "id, ticket_id (FK tickets.id), author_id (FK users.id), body (Text), created_at", "Records immutable comment author ID server-side from authenticated user."],
            ["UserRegister / UserOut", "username regex ^[a-zA-Z0-9_.-]+$, email regex, password 8..128; UserOut returns id, username, email, role", "Blocks malformed credentials and guarantees hashed_password never leaves API."],
            ["ALLOWED_TRANSITIONS", "open -> in_progress -> resolved -> closed (closed is terminal)", "Rejects out-of-order status jumps (e.g., open -> closed) with HTTP 400 Bad Request."],
        ],
        [1.75, 2.65, 2.4],
    )

    add_heading_2(doc, "5.4 Complete Ticket API endpoint reference (11 routes)")
    add_styled_table(
        doc,
        ["Endpoint", "Dependency / Guard", "Behavior & Status Codes"],
        [
            ["GET /health", "Public", "Liveness probe returning {'status': 'ok'} (200)."],
            ["POST /auth/register", "Public + UserRegister", "Checks duplicate username/email (409); hashes password; creates user (201)."],
            ["POST /auth/token", "OAuth2PasswordRequestForm", "Validates bcrypt hash; returns JWT bearer token (200) or 401."],
            ["GET /auth/me", "get_current_user", "Returns authenticated UserOut profile without hashed_password (200 / 401)."],
            ["POST /tickets", "get_current_user", "Creates ticket owned by current_user.id with trimmed strings (201 / 401)."],
            ["GET /tickets?search=", "get_current_user", "Lists own tickets (employee) or all (agent); parameterized .contains() filter (200)."],
            ["GET /tickets/{ticket_id}", "get_current_user + owner/agent", "Calls _ensure_ticket_access; returns 200, 403 (IDOR), or 404."],
            ["PATCH /tickets/{ticket_id}", "get_current_user + strict owner", "Only ticket.owner_id == current_user.id can edit title/description (200 / 403 / 404)."],
            ["PATCH /tickets/{ticket_id}/status", "require_role(UserRole.AGENT)", "Agent-only route validating ALLOWED_TRANSITIONS (200 / 400 / 403 / 404)."],
            ["POST /tickets/{ticket_id}/comments", "get_current_user + owner/agent", "Owner or agent adds comment; records author_id server-side (201 / 403 / 404)."],
            ["DELETE /tickets/{ticket_id}", "require_role(UserRole.AGENT)", "Agent-only route deleting ticket & cascading comments (204 / 403 / 404)."],
        ],
        [1.95, 1.7, 3.15],
    )

    add_heading_2(doc, "5.5 Hardened RBAC & ownership enforcement (ticket_app/main.py & security.py)")
    add_code_block(
        doc,
        """def require_role(*allowed_roles: UserRole) -> Callable[[User], User]:
    allowed_values = {role.value for role in allowed_roles}
    def _dependency(current_user: Annotated[User, Depends(get_current_user)]) -> User:
        if current_user.role not in allowed_values:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions for this resource")
        return current_user
    return _dependency

def _ensure_ticket_access(ticket: Ticket, current_user: User) -> None:
    if current_user.role == UserRole.AGENT.value:
        return
    if ticket.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this ticket",
        )

@app.patch("/tickets/{ticket_id}/status", response_model=TicketOut)
def update_ticket_status(
    ticket_id: int,
    body: TicketStatusUpdate,
    _agent: Annotated[User, Depends(require_role(UserRole.AGENT))],
    db: Annotated[Session, Depends(get_db)],
) -> Ticket:
    ticket = _get_ticket_or_404(db, ticket_id)
    if body.status.value not in ALLOWED_TRANSITIONS[ticket.status]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Invalid transition from {ticket.status} to {body.status.value}")
    ticket.status = body.status.value
    db.commit()
    db.refresh(ticket)
    return ticket""",
    )

    add_heading_2(doc, "5.6 Authorization (AuthZ) test matrix")
    add_styled_table(
        doc,
        ["Actor / State", "Endpoint & Action", "Expected", "Result"],
        [
            ["Unauthenticated", "GET /tickets, POST /tickets, tampered JWT", "401 Unauthorized", "Pass (401)"],
            ["Bad password", "POST /auth/token with wrong password", "401 Unauthorized", "Pass (401)"],
            ["Employee (owner)", "GET /tickets/{own_id}, PATCH /tickets/{own_id}", "200 OK", "Pass (200)"],
            ["Employee (IDOR)", "GET, PATCH, POST comment on other user's ticket", "403 Forbidden", "Pass (403)"],
            ["Employee (RBAC)", "PATCH /tickets/{id}/status, DELETE /tickets/{id}", "403 Forbidden", "Pass (403)"],
            ["Agent", "GET all tickets, POST comment, PATCH status", "200 / 201 OK", "Pass (200/201)"],
            ["Agent", "DELETE /tickets/{id}; invalid status jump", "204 / 400", "Pass (204 / 400)"],
            ["SQLi payload", "GET /tickets?search=' OR '1'='1", "200 [] (safe)", "Pass (200 [])"],
        ],
        [1.4, 2.75, 1.35, 1.3],
    )

    # 6. Verification, SAST & pip-audit
    add_heading_1(doc, "6. Verification, SAST & dependency audit results")
    add_body(
        doc,
        "All 8 automated tests across tests/test_tasks_auth.py (3 tests) and tests/test_ticket_app.py (5 tests) "
        "pass using an isolated in-memory SQLite database fixture with 94% total line coverage across ticket_app "
        "and tasks_auth.py (100% on config.py, models.py, schemas.py; 97% on main.py; 96% on security.py).",
    )

    add_styled_table(
        doc,
        ["Module", "Statements", "Missed", "Coverage", "Missed Lines"],
        [
            ["tasks_auth.py", "97", "12", "88%", "87-88, 92, 106, 119, 147, 162, 165-169"],
            ["ticket_app/__init__.py", "0", "0", "100%", "-"],
            ["ticket_app/config.py", "19", "0", "100%", "-"],
            ["ticket_app/database.py", "15", "4", "73%", "26-30 (overridden get_db in fixture)"],
            ["ticket_app/main.py", "118", "4", "97%", "76, 85, 101, 209"],
            ["ticket_app/models.py", "47", "0", "100%", "-"],
            ["ticket_app/schemas.py", "47", "0", "100%", "-"],
            ["ticket_app/security.py", "45", "2", "96%", "65, 68"],
            ["TOTAL", "388", "22", "94%", "8 passed"],
        ],
        [1.8, 0.9, 0.75, 0.85, 2.5],
    )

    add_figure(
        doc,
        SHOTS / "fig3_pytest_coverage.png",
        "Figure 3. Actual pytest coverage run: 8 passed, 388 statements, 94% line coverage.",
    )

    add_figure(
        doc,
        SHOTS / "fig4_bandit_after.png",
        "Figure 4. Bandit SAST scan after remediation across ticket_app and tasks_auth.py: 0 issues across 566 lines.",
    )

    add_body(
        doc,
        "Running pip-audit initially detected 12 known CVEs in the virtual environment's bundled pip 25.2. "
        "Upgrading pip to 26.3.1 remediated all findings, leaving zero known dependency vulnerabilities.",
    )
    add_figure(
        doc,
        SHOTS / "fig5_pip_audit.png",
        "Figure 5. Dependency audit (pip-audit) before and after upgrading pip 25.2 -> 26.3.1.",
    )

    add_heading_2(doc, "6.1 Threat list and mitigations (5 threats)")
    add_styled_table(
        doc,
        ["Threat", "OWASP Category", "Mitigation implemented"],
        [
            [
                "1. Broken Object Level Authorization (IDOR)",
                "A01:2025 Broken Access Control",
                "_ensure_ticket_access checks ticket.owner_id == current_user.id unless role == agent.",
            ],
            [
                "2. Privilege escalation to agent routes",
                "A01:2025 Broken Access Control",
                "require_role(UserRole.AGENT) enforced server-side on /status and DELETE routes.",
            ],
            [
                "3. Offline credential cracking",
                "A04:2025 Cryptographic Failures",
                "Passwords salted and hashed via bcrypt.gensalt(); hashed_password excluded from UserOut.",
            ],
            [
                "4. SQL injection in ticket search",
                "A05:2025 Injection",
                "SQLAlchemy ORM .contains() parameterized binding; zero string-formatted SQL.",
            ],
            [
                "5. Forged JWTs / error-info disclosure",
                "A02:2025 Security Misconfiguration",
                "JWT_SECRET_KEY loaded from env var; generic 500 JSON handler and security headers added.",
            ],
        ],
        [2.05, 1.8, 2.95],
    )

    # 7. Knowledge check
    add_heading_1(doc, "7. Knowledge check")
    qa_items = [
        (
            "Q1. An employee changes the ticket ID in the URL and views another user's ticket. Which OWASP category is this?",
            "Broken Access Control (IDOR / A01:2025). Fix by enforcing server-side ownership and role checks on every object lookup.",
        ),
        (
            "Q2. Where should a JWT signing secret live?",
            "In a secrets manager or environment variable (e.g., JWT_SECRET_KEY), never hardcoded in source code or committed to Git.",
        ),
        (
            "Q3. What is the difference between HTTP 401 and HTTP 403?",
            "401 Unauthorized means the caller is not authenticated (missing, invalid, or expired token); 403 Forbidden means the caller is authenticated but lacks permission.",
        ),
        (
            "Q4. An AI assistant suggests MD5 for hashing user passwords. How should you respond?",
            "Reject it immediately. MD5 is fast and broken for password storage; replace with an adaptive slow hash such as bcrypt or Argon2.",
        ),
    ]
    for q, a in qa_items:
        add_body(doc, f"{q}\n{a}", space_after=5)

    p_take = doc.add_paragraph()
    p_take.paragraph_format.space_before = Pt(6)
    p_take.paragraph_format.space_after = Pt(4)
    p_take.paragraph_format.line_spacing = 1.15
    rt1 = p_take.add_run("My takeaway: ")
    rt1.bold = True
    rt1.font.name = "Calibri"
    rt1.font.size = Pt(10)
    rt1.font.color.rgb = TEXT_DARK
    rt2 = p_take.add_run(
        "Authentication (401) and authorization (403) must be enforced server-side on every resource, "
        "AI-generated code must always be audited against OWASP Top 10 risks, and clean SAST + dependency scans "
        "alongside negative AuthZ tests provide verifiable proof that controls hold."
    )
    rt2.font.name = "Calibri"
    rt2.font.size = Pt(10)
    rt2.font.color.rgb = TEXT_DARK

    doc.save(OUT_DOCX)
    print(f"Generated {OUT_DOCX}")


if __name__ == "__main__":
    build_doc()
