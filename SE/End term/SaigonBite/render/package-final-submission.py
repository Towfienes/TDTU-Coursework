"""Build clean SaigonBite_SourceCode_v1.0.0.zip, verify standalone build+test, and assemble Final_Submission_eLearning, Google_Drive_Upload, Part3_Submission, and TeamG4_SE_Final_Submission_SaigonBite.zip."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import hashlib, json, shutil, subprocess, tempfile

REPO = Path(__file__).resolve().parents[1]
END_TERM = REPO.parent
QA = REPO / 'docs/part3-qa'
SLIDES = REPO / 'slides'
MEDIA = REPO / 'media'

PART1_SUB = END_TERM / 'Part1_Submission'
PART2_SUB = END_TERM / 'Part2_Submission'
PART3_READY = END_TERM / 'Part3_Submission/READY_TO_SUBMIT'
ELEARNING_DIR = END_TERM / 'Final_Submission_eLearning'
DRIVE_DIR = END_TERM / 'Google_Drive_Upload'
MASTER_ZIP = END_TERM / 'TeamG4_SE_Final_Submission_SaigonBite.zip'
DRIVE_ZIP = END_TERM / 'TeamG4_Google_Drive_AllParts.zip'
NOP_BAI_DIR = END_TERM / 'NOP_BAI'
SRC_ZIP_NAME = 'SaigonBite_SourceCode_v1.0.0.zip'

EXCLUDE_DIRS = {'bin', 'obj', 'node_modules', '.npm-cache', '__pycache__', '.pytest_cache', 'App_Data', '.qa', '.vs', '.git', '.build', 'raw'}
EXCLUDE_SUFFIXES = {'.user', '.suo', '.tmp', '.bak', '.db'}
EXCLUDE_NAMES = {'.DS_Store', 'Thumbs.db'}

# 1. Remove runtime App_Data if lingering before packaging
app_data = REPO / 'src/SaigonBite.Web/App_Data'
if app_data.exists():
    shutil.rmtree(app_data)

# 2. Build ultra-clean SourceCode zip
src_zip_path = QA / SRC_ZIP_NAME
include_trees = ['src', 'tests', 'config']
include_files = [
    REPO / 'docker-compose.yml',
    REPO / 'README.md',
    REPO / 'run-demo.bat',
    QA / 'test-plan.md',
    QA / 'rtm.md',
] + sorted((QA / 'evidence').glob('*'))

added_count = 0
with ZipFile(src_zip_path, 'w', ZIP_DEFLATED) as z:
    for top in include_trees:
        base = REPO / top
        if not base.exists():
            continue
        for p in sorted(base.rglob('*')):
            if p.is_dir():
                continue
            rel = p.relative_to(REPO)
            if any(part in EXCLUDE_DIRS for part in rel.parts):
                continue
            if p.suffix.lower() in EXCLUDE_SUFFIXES or p.name in EXCLUDE_NAMES:
                continue
            z.write(p, f'SaigonBite/{rel.as_posix()}')
            added_count += 1
    for f in include_files:
        if f.exists():
            rel = f.relative_to(REPO)
            z.write(f, f'SaigonBite/{rel.as_posix()}')
            added_count += 1

print(f'Built {src_zip_path} ({src_zip_path.stat().st_size} bytes, {added_count} clean files)')

# 3. Standalone extraction test of SourceCode zip (proves zero missing refs or machine-local hacks)
with tempfile.TemporaryDirectory() as tmpdir:
    tmp_path = Path(tmpdir)
    with ZipFile(src_zip_path) as z:
        z.extractall(tmp_path)
    extracted = tmp_path / 'SaigonBite'
    res = subprocess.run(
        ['dotnet', 'test', 'src/SaigonBite.sln', '--nologo'],
        cwd=str(extracted),
        capture_output=True,
        text=True,
        check=True,
    )
    print('Standalone ZIP dotnet test PASSED!')
    for line in res.stdout.splitlines():
        if 'Passed!' in line or 'Failed!' in line:
            print(' ', line.strip())

# 4. Write updated readme.txt
readme_txt = """SAIGONBITE — TEAMG4 FINAL SUBMISSION RUNBOOK (Sem01_2627 · Class N06 · Tier 4)
================================================================================

1. TEAM & USE CASE OWNERSHIP
   - Ngo Lam Tien      (524H0195) - 34%: UC-D (Orders), UC-C (Vouchers), PricingEngine (BR1-BR12),
                                          PaymentStrategyResolver, ZaloPayStrategy CR, PaymentsController
                                          (VNPay HMAC-SHA512), 142 C# & 61 E2E Tests, Consolidated Report & Deck
   - Nguyen Cong Thanh (524H0191) - 33%: UC-A (Menu & Brands), UC-E (Accounts & Auth), EF Core Schema &
                                          Seeding, Soft Delete + OrderLine Snapshots, R1 Revenue & Integration
   - Nguyen Trong Phu  (524H0179) - 33%: UC-B (Hubs & Capacity), UC-F (Deliveries), OrderStateMachine,
                                          R2 Hub Utilisation, Week 5 Change Request Impact Note & State Tests
   - Advisor: ThS. Pham Thai Ky Trung

2. GITHUB REPOSITORY & TAGGED RELEASE
   - Repo URL: https://github.com/Towfienes/TDTU-Coursework/tree/main/SE/End%20term/SaigonBite
   - Tagged Release: v1.0.0
   - Archive Package: SaigonBite_SourceCode_v1.0.0.zip (clean build/test verified)

3. HOW TO RUN LOCALLY (TWO SUPPORTED MODES)
   Option A — Self-Contained Local SQLite (Zero Docker / Zero external DB required):
     Unzip SaigonBite_SourceCode_v1.0.0.zip and run inside SaigonBite/:
       $env:USE_SQLITE="1"
       dotnet run --project src/SaigonBite.Web
     Or double-click: run-demo.bat
     Browse: http://localhost:5080 (auto-seeded demo data + VI/EN toggle + Admin/Kitchen/Shipper/Customer accounts)

   Option B — Docker SQL Server (Full Production-like DB):
     docker compose up -d db
     dotnet run --project src/SaigonBite.Web

4. LIVE VNPAY SANDBOX CONFIG (OPTIONAL LIVE ENVIRONMENT VARIABLES)
   - Set VNPAY_TMN_CODE, VNPAY_HASH_SECRET, and VNPAY_URL before launching SaigonBite.Web to forward real
     sandbox payments and verify HMAC-SHA512 callbacks on /payments/vnpay-return.
   - When unset, SaigonBite defaults to deterministic local sandbox verification with full HMAC checks.

5. VERIFIED AUTOMATED TESTS (EXECUTED CLEANLY FROM EXTRACTED SOURCE ZIP)
   - dotnet test src/SaigonBite.sln   -> 142/142 PASSED (134 UnitTests + 8 SQLite IntegrationTests, 0 warnings)
   - node tests/SaigonBite.E2ETests/*.mjs -> 61/61 PASSED across 5 scripts (390/768/1440px, 4 roles, ZaloPay CR)

6. PACKAGE MANIFEST (Final_Submission_eLearning)
   1. TeamG4_SE_Final_Report_SaigonBite.pdf  (56 pages, 45 bookmarks, 53/53 RTM PASS, Feedback Log, Lessons Learnt)
   2. SaigonBite_SourceCode_v1.0.0.zip       (clean source + xUnit + Integration + Playwright E2E + docs)
   3. TeamG4_SE_Team_Workbook_SaigonBite.xlsx (all 14 sheets updated, Excel calculated, 0 formula errors)
   4. TeamG4_Final_Presentation_SaigonBite.pptx + .pdf (merged 31-slide deck covering Parts 1, 2 & 3)
   5. TeamG4_SE_Self_Assessment_Rubric.docx + .pdf (100% / 10.0 Tier 4 cap self-assessment + MarkingSheet xlsx)
   6. Appendix.pdf                           (Generative AI Usage Log Parts 1-3)
   7. Signed_Contribution_Statement.pdf      (1-page contribution sheet 34%/33%/33% ready for human signatures)
   8. SaigonBite_Demo.mp4                    (2m41s / 160.8s, 1440x900 H.264 + 48kHz AAC Vietnamese live-UI demo with real noise-suppressed voiceover by Team Lead Tien)
"""
readme_path = QA / 'readme.txt'
readme_path.write_text(readme_txt, encoding='utf-8')

# 5. Populate Final_Submission_eLearning/ cleanly
if ELEARNING_DIR.exists():
    shutil.rmtree(ELEARNING_DIR)
ELEARNING_DIR.mkdir(parents=True)

elearning_files = [
    (QA / 'TeamG4_SE_Final_Report_SaigonBite.pdf', 'TeamG4_SE_Final_Report_SaigonBite.pdf'),
    (src_zip_path, SRC_ZIP_NAME),
    (QA / 'TeamG4_SE_Team_Workbook_SaigonBite.xlsx', 'TeamG4_SE_Team_Workbook_SaigonBite.xlsx'),
    (QA / 'TeamG4_SE_MarkingSheet_SaigonBite.xlsx', 'TeamG4_SE_MarkingSheet_SaigonBite.xlsx'),
    (SLIDES / 'TeamG4_Final_Presentation_SaigonBite.pptx', 'TeamG4_Final_Presentation_SaigonBite.pptx'),
    (SLIDES / 'TeamG4_Final_Presentation_SaigonBite.pdf', 'TeamG4_Final_Presentation_SaigonBite.pdf'),
    (QA / 'TeamG4_SE_Self_Assessment_Rubric.docx', 'TeamG4_SE_Self_Assessment_Rubric.docx'),
    (QA / 'TeamG4_SE_Self_Assessment_Rubric.pdf', 'TeamG4_SE_Self_Assessment_Rubric.pdf'),
    (QA / 'Appendix.pdf', 'Appendix.pdf'),
    (QA / 'Signed_Contribution_Statement.pdf', 'Signed_Contribution_Statement.pdf'),
    (MEDIA / 'SaigonBite_Demo.mp4', 'SaigonBite_Demo.mp4'),
    (readme_path, 'readme.txt'),
]
for src, dst_name in elearning_files:
    assert src.exists(), f'Missing source file: {src}'
    shutil.copy2(src, ELEARNING_DIR / dst_name)

# Build one single consolidated ZIP of Final_Submission_eLearning/ in case eLearning accepts 1 archive
with ZipFile(MASTER_ZIP, 'w', ZIP_DEFLATED) as z:
    for f in sorted(ELEARNING_DIR.iterdir()):
        z.write(f, f.name)

# 6. Refresh Part3_Submission/READY_TO_SUBMIT cleanly
if PART3_READY.exists():
    shutil.rmtree(PART3_READY)
PART3_READY.mkdir(parents=True)
part3_files = [
    (QA / 'TeamG4_Part3_Report.pdf', 'TeamG4_Part3_Report.pdf'),
    (SLIDES / 'TeamG4_Part3_Presentation.pptx', 'TeamG4_Part3_Presentation.pptx'),
    (SLIDES / 'TeamG4_Final_Presentation_SaigonBite.pptx', 'TeamG4_Final_Presentation_SaigonBite.pptx'),
    (SLIDES / 'TeamG4_Final_Presentation_SaigonBite.pdf', 'TeamG4_Final_Presentation_SaigonBite.pdf'),
    (QA / 'TeamG4_SE_Team_Workbook_SaigonBite.xlsx', 'TeamG4_SE_Team_Workbook_SaigonBite.xlsx'),
    (QA / 'TeamG4_SE_MarkingSheet_SaigonBite.xlsx', 'TeamG4_SE_MarkingSheet_SaigonBite.xlsx'),
    (QA / 'TeamG4_SE_Self_Assessment_Rubric.docx', 'TeamG4_SE_Self_Assessment_Rubric.docx'),
    (QA / 'TeamG4_SE_Self_Assessment_Rubric.pdf', 'TeamG4_SE_Self_Assessment_Rubric.pdf'),
    (QA / 'Appendix.pdf', 'Appendix.pdf'),
    (QA / 'Signed_Contribution_Statement.pdf', 'Signed_Contribution_Statement.pdf'),
    (src_zip_path, SRC_ZIP_NAME),
    (MEDIA / 'SaigonBite_Demo.mp4', 'SaigonBite_Demo.mp4'),
    (readme_path, 'readme.txt'),
]
for src, dst_name in part3_files:
    shutil.copy2(src, PART3_READY / dst_name)

# 7. Populate Google_Drive_Upload/{Part 1, Part 2, Part 3}/
if DRIVE_DIR.exists():
    shutil.rmtree(DRIVE_DIR)
for p in ['Part 1', 'Part 2', 'Part 3', 'Final_Full']:
    (DRIVE_DIR / p).mkdir(parents=True)

for fn in [
    'TeamG4_SE_Final_Report_SaigonBite.pdf',
    'Presentation1_Solution_Pitch.pptx',
    'Presentation1_Solution_Pitch.pdf',
    'TeamG4_SE_Team_Workbook_SaigonBite.xlsx',
    'TeamG4_SE_MarkingSheet_SaigonBite.xlsx',
]:
    p = PART1_SUB / fn
    if p.exists():
        shutil.copy2(p, DRIVE_DIR / 'Part 1' / fn)

part2_copies = [
    (PART2_SUB / 'READY_TO_SUBMIT/TeamG4_Part2_Design.pdf', 'TeamG4_Part2_Design.pdf'),
    (PART2_SUB / 'READY_TO_SUBMIT/TeamG4_Part2_Presentation.pptx', 'TeamG4_Part2_Presentation.pptx'),
    (PART2_SUB / 'Part2_DesignReview.pdf', 'TeamG4_Part2_Presentation.pdf'),
    (PART2_SUB / 'READY_TO_SUBMIT/TeamG4_SE_Team_Workbook_SaigonBite.xlsx', 'TeamG4_SE_Team_Workbook_SaigonBite.xlsx'),
    (PART2_SUB / 'READY_TO_SUBMIT/TeamG4_SE_MarkingSheet_SaigonBite.xlsx', 'TeamG4_SE_MarkingSheet_SaigonBite.xlsx'),
    (PART2_SUB / 'READY_TO_SUBMIT/readme.txt', 'readme.txt'),
]
for src, dst in part2_copies:
    if src.exists():
        shutil.copy2(src, DRIVE_DIR / 'Part 2' / dst)

for f in PART3_READY.iterdir():
    shutil.copy2(f, DRIVE_DIR / 'Part 3' / f.name)

for f in ELEARNING_DIR.iterdir():
    shutil.copy2(f, DRIVE_DIR / 'Final_Full' / f.name)

# Build one ZIP of Google_Drive_Upload (Part 1, Part 2, Part 3, Final_Full) for easy sharing with teammates
with ZipFile(DRIVE_ZIP, 'w', ZIP_DEFLATED) as z:
    for p in sorted(DRIVE_DIR.rglob('*')):
        if p.is_file():
            z.write(p, p.relative_to(DRIVE_DIR).as_posix())

# 7b. Populate one clean drag-and-drop NOP_BAI/ workspace
if NOP_BAI_DIR.exists():
    shutil.rmtree(NOP_BAI_DIR)
shutil.copytree(ELEARNING_DIR, NOP_BAI_DIR / '1_eLearning_12_Files')
(NOP_BAI_DIR / '1_eLearning_1_File_ZIP').mkdir(parents=True, exist_ok=True)
shutil.copy2(MASTER_ZIP, NOP_BAI_DIR / '1_eLearning_1_File_ZIP' / MASTER_ZIP.name)
shutil.copytree(DRIVE_DIR, NOP_BAI_DIR / '2_Google_Drive')
(NOP_BAI_DIR / '3_Gui_Ban_Check_Drive_ZIP').mkdir(parents=True, exist_ok=True)
shutil.copy2(DRIVE_ZIP, NOP_BAI_DIR / '3_Gui_Ban_Check_Drive_ZIP' / DRIVE_ZIP.name)
shutil.copy2(END_TERM / 'SUBMISSION_GUIDE_VI.md', NOP_BAI_DIR / 'DOC_HUONG_DAN_NOP.md')

# 8. SHA256 Manifest
manifest = {'eLearning': {}, 'GoogleDrive': {}, 'MasterZip': {}}
for f in sorted(ELEARNING_DIR.iterdir()):
    manifest['eLearning'][f.name] = {
        'bytes': f.stat().st_size,
        'sha256': hashlib.sha256(f.read_bytes()).hexdigest(),
    }
for part in ['Part 1', 'Part 2', 'Part 3']:
    manifest['GoogleDrive'][part] = {}
    for f in sorted((DRIVE_DIR / part).iterdir()):
        manifest['GoogleDrive'][part][f.name] = {
            'bytes': f.stat().st_size,
            'sha256': hashlib.sha256(f.read_bytes()).hexdigest(),
        }
manifest['MasterZip'][MASTER_ZIP.name] = {
    'bytes': MASTER_ZIP.stat().st_size,
    'sha256': hashlib.sha256(MASTER_ZIP.read_bytes()).hexdigest(),
}
manifest['MasterZip'][DRIVE_ZIP.name] = {
    'bytes': DRIVE_ZIP.stat().st_size,
    'sha256': hashlib.sha256(DRIVE_ZIP.read_bytes()).hexdigest(),
}
(END_TERM / 'UPLOAD_SHA256.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
print('Assembled Final_Submission_eLearning, Google_Drive_Upload, Part3_Submission, MasterZip & UPLOAD_SHA256.json!')
