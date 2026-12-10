"""Merge Part 1, Part 2, and Part 3 PowerPoint presentations into one final consolidated PPTX + PDF."""
from pathlib import Path
import subprocess
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
END_TERM = REPO.parent
TDTU = REPO.parents[2]
LOGO = TDTU / 'docs/report-reference/tdtu-logo.png'

PART1_PPTX = END_TERM / 'Part1_Submission/Presentation1_Solution_Pitch.pptx'
PART2_PPTX = END_TERM / 'Part2_Submission/READY_TO_SUBMIT/TeamG4_Part2_Presentation.pptx'
PART3_PPTX = HERE / 'TeamG4_Part3_Presentation.pptx'

COVER_PPTX = REPO / 'render/.build/final_cover_dividers.pptx'
COVER_PPTX.parent.mkdir(parents=True, exist_ok=True)
OUT_PPTX = HERE / 'TeamG4_Final_Presentation_SaigonBite.pptx'
OUT_PDF = HERE / 'TeamG4_Final_Presentation_SaigonBite.pdf'

BLACK = RGBColor(0x11, 0x11, 0x11)
DARK = RGBColor(0x2B, 0x2B, 0x2B)
GREY = RGBColor(0x5A, 0x5A, 0x5A)
HAIR = RGBColor(0xC4, 0xC4, 0xC4)
FONT = 'Arial'


def add_line(slide, x, y, w, h=Pt(0.75), color=BLACK):
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    shp.line.fill.background()


def add_text(slide, x, y, w, h, text, size=14, bold=False, italic=False, color=BLACK, align=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color


def make_divider_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # 0: Consolidated Cover
    s0 = prs.slides.add_slide(blank)
    if LOGO.exists():
        s0.shapes.add_picture(str(LOGO), Inches(0.83), Inches(0.6), width=Inches(1.15))
    add_text(s0, Inches(2.15), Inches(0.66), Inches(9.5), Inches(0.6),
             'TON DUC THANG UNIVERSITY\nFaculty of Information Technology · Software Engineering (Sem01_2627 · Class N06)',
             size=12, bold=True, color=GREY)
    add_line(s0, Inches(0.83), Inches(1.42), Inches(11.67), Pt(0.75), BLACK)
    add_text(s0, Inches(0.83), Inches(1.75), Inches(11.67), Inches(0.35),
             'FINAL CONSOLIDATED PRESENTATION (PARTS 1, 2 & 3)  ·  TIER 4 TARGET', size=13, bold=True, color=GREY)
    add_text(s0, Inches(0.83), Inches(2.15), Inches(11.67), Inches(0.85), 'SaigonBite', size=44, bold=True, color=BLACK)
    add_text(s0, Inches(0.83), Inches(3.0), Inches(11.67), Inches(0.45),
             'Cloud-Kitchen Food Delivery Hub — Proposal, Architecture, Implementation & QA',
             size=20, italic=True, color=DARK)
    add_line(s0, Inches(0.83), Inches(3.6), Inches(1.8), Pt(3.0), BLACK)
    add_text(s0, Inches(0.83), Inches(3.95), Inches(11.67), Inches(1.5),
             'Ngô Lâm Tiến (524H0195) — UC-D Place & Manage Orders, UC-C Vouchers, PricingEngine & Payments\n'
             'Nguyễn Công Thành (524H0191) — UC-A Menu & Brands, UC-E User Accounts, Schema & R1 Revenue\n'
             'Nguyễn Trọng Phú (524H0179) — UC-B Hubs & Capacity, UC-F Deliveries, R2 Utilisation & Change Request',
             size=16, color=BLACK)
    add_text(s0, Inches(0.83), Inches(5.85), Inches(11.67), Inches(0.4),
             'TeamG4  ·  Advisor: ThS. Phạm Thái Kỳ Trung  ·  12 December 2026', size=14, color=GREY)
    s0.notes_slide.notes_text_frame.text = (
        'Consolidated Final Presentation combining Part 1 (Solution Pitch, 5 slides), '
        'Part 2 (Design Review, 12 slides), and Part 3 (Implementation & Live Demo, 10 slides).'
    )

    sections = [
        ('PART 1 OF 3', 'Project Proposal & Requirements Engineering',
         'Solution Pitch · Client Problem · BR1–BR18 Pricing & Lifecycle · Use Case Ownership · QA Plan (5 Slides)',
         'Part 1 section divider: introduces the 5 slides from Presentation 1.'),
        ('PART 2 OF 3', 'Software Design, Architecture & UI/UX',
         'Use Case Model · Order State Diagram · CRC Cards · Payment Strategy · Schema · MVC Architecture · 4-Stage Figma (12 Slides)',
         'Part 2 section divider: introduces the 12 slides from Presentation 2.'),
        ('PART 3 OF 3', 'Implementation, QA Testing & Live Product Demo',
         'ASP.NET Core MVC (.NET 8) · ZaloPay Change Request · 142 C# Tests · 61 Playwright E2E Checks · 53/53 RTM PASS (10 Slides)',
         'Part 3 section divider: introduces the 10 slides from Presentation 3.'),
    ]
    for kicker, title, sub, note in sections:
        s = prs.slides.add_slide(blank)
        if LOGO.exists():
            s.shapes.add_picture(str(LOGO), Inches(0.83), Inches(0.55), width=Inches(0.75))
        add_text(s, Inches(1.75), Inches(0.68), Inches(9.5), Inches(0.35), f'SAIGONBITE · TEAMG4  |  {kicker}', size=12, bold=True, color=GREY)
        add_line(s, Inches(0.83), Inches(1.25), Inches(11.67), Pt(0.75), BLACK)
        add_text(s, Inches(0.83), Inches(2.55), Inches(11.67), Inches(0.85), title, size=34, bold=True, color=BLACK)
        add_line(s, Inches(0.83), Inches(3.5), Inches(1.6), Pt(3.0), BLACK)
        add_text(s, Inches(0.83), Inches(3.85), Inches(11.67), Inches(0.9), sub, size=18, italic=True, color=DARK)
        add_line(s, Inches(0.83), Inches(6.95), Inches(11.67), Pt(0.75), HAIR)
        add_text(s, Inches(0.83), Inches(7.02), Inches(11.67), Inches(0.3), 'SaigonBite · TeamG4 · Consolidated Final Deck', size=11, color=GREY)
        s.notes_slide.notes_text_frame.text = note

    prs.save(COVER_PPTX)


make_divider_deck()

# Assemble via PowerPoint COM so every original Part 1, Part 2, and Part 3 shape, image, table, and note stays intact.
ps = f"""
$ErrorActionPreference = 'Stop'
$ppt = New-Object -ComObject PowerPoint.Application
$ppt.Visible = [Microsoft.Office.Core.MsoTriState]::msoTrue
try {{
  $dest = $ppt.Presentations.Open('{str(COVER_PPTX).replace("'", "''")}', $false, $false, $false)
  # Currently dest has 4 slides: [1: Cover, 2: Div P1, 3: Div P2, 4: Div P3]
  # Insert Part 3 after slide 4, Part 2 after slide 3, Part 1 after slide 2 (reverse order keeps indices exact!)
  $p3 = '{str(PART3_PPTX).replace("'", "''")}'
  $p2 = '{str(PART2_PPTX).replace("'", "''")}'
  $p1 = '{str(PART1_PPTX).replace("'", "''")}'
  [void]$dest.Slides.InsertFromFile($p3, 4, 1, 10)
  [void]$dest.Slides.InsertFromFile($p2, 3, 1, 12)
  [void]$dest.Slides.InsertFromFile($p1, 2, 1, 5)
  $dest.SaveAs('{str(OUT_PPTX).replace("'", "''")}')
  $dest.SaveAs('{str(OUT_PDF).replace("'", "''")}', 32)  # 32 = ppSaveAsPDF
  Write-Host "Merged slide count:" $dest.Slides.Count
  $dest.Close()
}} finally {{
  $ppt.Quit()
}}
"""
subprocess.run(['powershell', '-NoProfile', '-Command', ps], check=True)
print('Saved', OUT_PPTX, 'and', OUT_PDF)
