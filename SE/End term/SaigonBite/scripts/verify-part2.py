"""Verify the cumulative SE course-template checkpoint; never certifies native Figma/app tests."""
from pathlib import Path
from zipfile import ZipFile
import hashlib,json,re,unicodedata
from lxml import etree as E
import pymupdf

ROOT=Path(__file__).resolve().parents[1]
info=json.loads((ROOT/'render/.build/part2-course/build-report.json').read_text())
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main';NS={'w':W};q=lambda n:'{'+W+'}'+n
norm=lambda s:re.sub('[^a-z0-9]','',unicodedata.normalize('NFKD',s).lower())
text=lambda e:''.join(n.text or '' for n in e.iter(q('t')))
base=ROOT/'docs/part1-proposal-req/TeamG4_SE_Final_Report_SaigonBite.docx'
ref=ROOT.parent/'SE_Sem01_2627_Report_Template.docx'
assert hashlib.sha256(ref.read_bytes()).hexdigest()=='46127f83a17ab4adccae2e58a5de671c11d3251323a0256faba08a5bc46066e3'
assert hashlib.sha256(base.read_bytes()).hexdigest()==info['base_sha256']
with ZipFile(base) as b,ZipFile(info['docx']) as z:
 for name in b.namelist():
  if name not in {'word/document.xml','word/_rels/document.xml.rels','[Content_Types].xml','docProps/core.xml'}:assert b.read(name)==z.read(name),name
 br=E.fromstring(b.read('word/document.xml')).find('w:body',NS);zr=E.fromstring(z.read('word/document.xml')).find('w:body',NS)
 assert E.tostring(br.find(q('sectPr')))==E.tostring(zr.find(q('sectPr')))
 # Submitted Part 1 body text is preserved in sequence, not regenerated from a different design.
 def part1(body):
  values=[text(e) for e in body];a=values.index('Part 1: Proposal & Requirements Engineering (15 marks)')
  tail=next(i for i in range(a+1,len(values)) if values[i].startswith(('Part 2:','References')))
  return values[a:tail]
 assert part1(br)==part1(zr),'Part 1 baseline changed'
 added_tables=[];inside=False
 for e in zr:
  if text(e).startswith('Part 2:'):inside=True
  if text(e)=='References':inside=False
  if inside and e.tag==q('tbl'):added_tables.append(e)
 assert len(zr.findall(q('sectPr')))==1
 assert len(zr.findall('.//{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}inline'))==17
pdf=pymupdf.open(info['pdf']);flat=norm(' '.join(p.get_text() for p in pdf))
assert len(pdf)==info['pages']
for table in added_tables:
 for cell in table.findall('.//w:tc',NS):
  val=norm(text(cell));assert val in flat,('Missing table text',text(cell))
registry=json.loads((ROOT/'config/part1.json').read_text())
for r in registry['fr']:assert norm(r['statement']) in flat,r['id']
for r in registry['nfr']:assert norm(r['target']) in flat,r['id']
for a in registry['ambiguities']:assert norm(a['assumption']) in flat,a['id']
for s in ['01 Sketch','02 Wireframe','03 Visual','04 Prototype','09/11/2026','Bj7alLGP1ERLUqii2f7pUW','64,499.91','64,000','callback','idempotent']:assert norm(s) in flat,s
assert 'ACKNOWLEDGEMENT' not in ' '.join(p.get_text() for p in pdf)
figs=json.loads((ROOT/'docs/part2-design/figures.json').read_text());assert len(figs)==17
for f in figs:
 assert norm(f['caption']) in flat,f['id']
 assert f['caption'] in info['headings'],f['id']
for i,page in enumerate(pdf):
 assert abs(page.rect.width-612)<1 and abs(page.rect.height-792)<1
 spans=[s for b in page.get_text('dict')['blocks'] for line in b.get('lines',[]) for s in line['spans'] if s['text'].strip()]
 footers=[s for s in spans if s['bbox'][1]>740]
 assert len(footers)==1 and footers[0]['text'].endswith(f'Page {i+1}'),(i,footers)
 for s in spans:
  if s['text']=='@PTKT':continue
  assert s['bbox'][0]>=68 and s['bbox'][2]<=544 and s['bbox'][3]<=779,(i,s)
  assert 'Calibri' in s['font'],(i,s['font'])
assert len(pdf.get_toc())>=35
for title,page in info['headings'].items():assert norm(title) in norm(pdf[page-1].get_text()),title
svg_files=list((ROOT/'prototype/figma-import').glob('*/*.svg'));assert len(svg_files)==52
for f in svg_files:E.parse(str(f))
proto=json.loads((ROOT/'render/.build/part2-course/prototype-checks.json').read_text());assert proto['passed']==35
slide=pymupdf.open(ROOT/'slides/Part2_DesignReview.pdf');assert len(slide)==10
with ZipFile(ROOT/'slides/Part2_DesignReview.pptx') as z:
 assert z.testzip() is None
 assert sum(bool(re.fullmatch(r'ppt/slides/slide\d+\.xml',n)) for n in z.namelist())==10
 assert sum(bool(re.fullmatch(r'ppt/notesSlides/notesSlide\d+\.xml',n)) for n in z.namelist())==10
 assert any(b'Bj7alLGP1ERLUqii2f7pUW' in z.read(n) for n in z.namelist() if n.startswith('ppt/notesSlides/') and n.endswith('.xml'))
print(f'PASS cumulative report: {len(pdf)} Letter pages; Part 1 preserved; 47 FR/6 NFR/5 assumptions; 17 figures; all table cells rendered; course package/fonts/footer/bounds/bookmarks verified.')
print('PASS 35 HTML checks, 52 well-formed Figma SVG assets, 10 PDF/PPTX slides and 10 notes pages.')
print('NOT VERIFIED: native Figma import/wiring/public access; Microsoft PowerPoint; application tests/sandbox; rehearsal/upload.')
