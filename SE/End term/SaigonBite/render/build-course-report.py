"""Append Part 2 to the retained Part 1 DOCX without rewriting its template parts."""
from copy import deepcopy
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import hashlib,json,re,subprocess,sys,time
from lxml import etree as E
from docx import Document
from docx.shared import Inches, Pt
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'docs/part1-proposal-req/TeamG4_SE_Final_Report_SaigonBite.docx'
REF=ROOT.parent/'SE_Sem01_2627_Report_Template.docx'
OUT=ROOT/'docs/part2-design'
TMP=ROOT/'render/.build/part2-course'
SKILL=Path('/home/towfienes/.codex/plugins/cache/openai-primary-runtime/documents/26.1025.11240/skills/documents')
TEAM=json.loads((ROOT/'config/team.json').read_text())
NAME=TEAM['project']['team_id']+'_SE_Final_Report_SaigonBite'
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
NS={'w':W}; q=lambda n:'{'+W+'}'+n
text=lambda e:''.join(t.text or '' for t in e.iter(q('t')))
TMP.mkdir(parents=True,exist_ok=True)
run=str(int(time.time()))
with ZipFile(BASE) as z: original={n:z.read(n) for n in z.namelist()}
with ZipFile(REF) as z: template=E.fromstring(z.read('word/document.xml')).find('w:body',NS)
reference_hash=hashlib.sha256(REF.read_bytes()).hexdigest()
doc=Document(BASE);body=doc._element.body
# The preserved Part 1 appendix follows the new Part 2 and a single shared References section.
start=next(i for i,e in enumerate(body) if e.tag==q('p') and text(e)=='References')
tail=[deepcopy(e) for e in list(body)[start:-1]]
for e in list(body)[start:-1]:body.remove(e)
# Chapter-scoped wording from the submitted Part 1 remains historically accurate.
# The title-page abstract and version describe the current cumulative checkpoint.
for p in doc.paragraphs:
 if text(p._p)=='SaigonBite': continue
for t in body.iter(q('t')):
 if t.text=='v1.0':t.text='v1.1 — Parts 1–2'
 if t.text=='25/10/2026':t.text=TEAM['project']['report_date']
 if t.text and t.text.startswith('SaigonBite addresses inconsistent prices'):
  t.text=t.text.replace('This Part 1 baseline specifies','Part 1 specifies').replace('implementation and execution evidence are later-phase deliverables.','Part 2 develops the use cases, behavioural and structural models, architecture and UI/UX. Implementation and execution evidence remain Part 3 deliverables.')
# Figure list follows TOC and precedes the original Feedback Log.
toc=body.find('w:sdt',NS);toc_content=toc.find('w:sdtContent',NS)
list_heading=deepcopy(template[33]);
for t in list_heading.iter(q('t')):t.text='List of Figures'
body.insert(list(body).index(toc)+1,list_heading)
lof=[];figures=[];expected_cells=[]

def clear(p):
 for e in list(p):
  if e.tag!=q('pPr'):p.remove(e)

def rich(p,value):
 existing=p.find('w:r/w:rPr',NS)
 props=deepcopy(existing) if existing is not None else E.Element(q('rPr'))
 clear(p)
 # Preserve emphasis while avoiding literal Markdown markup in Word.
 for token in re.split(r'(\*\*[^*]+\*\*|`[^`]+`|(?<!\*)\*[^*]+\*(?!\*))',value):
  if not token:continue
  r=E.SubElement(p,q('r'));pr=deepcopy(props);r.append(pr)
  if token.startswith('**') and token.endswith('**'):E.SubElement(pr,q('b'));token=token[2:-2]
  elif token.startswith('*') and token.endswith('*'):E.SubElement(pr,q('i'));token=token[1:-1]
  elif token.startswith('`') and token.endswith('`'):token=token[1:-1]
  token=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',r'\1 (\2)',token)
  for i,line in enumerate(token.split('\n')):
   if i:E.SubElement(r,q('br'))
   node=E.SubElement(r,q('t'));node.set('{http://www.w3.org/XML/1998/namespace}space','preserve');node.text=line
 return p

def paragraph(value,prototype=26):
 e=deepcopy(template[prototype]);rich(e,value);body.insert(len(body)-1,e);return e

def heading(value,level):
 e=paragraph(value,{1:59,2:60,3:65}[level])
 if level==1 or value.startswith('2.6.3'):
  E.SubElement(e.find(q('pPr')),q('pageBreakBefore'))
 return e

def table(headers,rows):
 expected_cells.extend(value for row in rows for value in row)
 t=deepcopy(template[84]); originals=t.findall(q('tr'))
 for r in originals:t.remove(r)
 n=len(headers)
 # Text-heavy fields get space; IDs/actors remain narrow.
 if n==2:widths=[2200,7160]
 elif n==3:widths=[1900,4800,2660]
 elif n==4:widths=[650,1550,5260,1900]
 elif n==5:widths=[700,1800,1800,2760,2300]
 elif n==6:widths=[550,1500,1550,1700,1760,2300]
 elif n==7:widths=[450,1100,1100,1400,2660,1900,750]
 else:widths=[9360//n]*n;widths[-1]+=9360-sum(widths)
 grid=t.find(q('tblGrid'))
 for e in list(grid):grid.remove(e)
 for width in widths:E.SubElement(grid,q('gridCol'),{q('w'):str(width)})
 for i,values in enumerate([headers]+rows):
  row=deepcopy(originals[0 if i==0 else 1]); cells=row.findall(q('tc'))
  for cell in cells:row.remove(cell)
  trpr=row.find(q('trPr'))
  if trpr is None:trpr=E.SubElement(row,q('trPr'))
  E.SubElement(trpr,q('cantSplit'))
  if i==0:E.SubElement(trpr,q('tblHeader'))
  for j,value in enumerate(values):
   cell=deepcopy(cells[min(j,len(cells)-1)]);p=cell.find(q('p'))
   for el in list(cell):
    if el.tag!=q('tcPr') and el is not p:cell.remove(el)
   cell.find('w:tcPr/w:tcW',NS).set(q('w'),str(widths[j]));rich(p,value)
   row.append(cell)
  t.append(row)
 body.insert(len(body)-1,t)

md=(OUT/'part2.md').read_text();lines=md.splitlines();i=0
while i<len(lines):
 line=lines[i].strip();i+=1
 if not line or line=='---':continue
 if line.startswith('## Appendix — figure index'):break
 h=re.match(r'^(#{1,3}) (.*)',line)
 if h:
  level=len(h[1]);title=h[2]
  if level==1:title='Part 2: Software Design, Architecture & UI/UX (20 marks)'
  heading(title,level);continue
 image=re.match(r'^!\[([^\]]+)\]\(([^)]+)\)',line)
 if image:
  caption,src=image.groups();asset=OUT/src
  if not asset.exists():asset=ROOT/'prototype'/src
  assert asset.exists(),asset
  if asset.suffix=='.svg':asset=TMP/(asset.stem+'.png')
  assert asset.exists(),('Run asset preparation',asset)
  from PIL import Image
  with Image.open(asset) as im:w,h=im.size
  width=min(6.5,7.2*w/h)
  p=doc.add_paragraph();p.alignment=1;p.paragraph_format.keep_with_next=True
  p.add_run().add_picture(str(asset),width=Inches(width))
  cap=paragraph(caption,26);pr=cap.find(q('pPr'))
  jc=pr.find(q('jc'))
  if jc is None:jc=E.SubElement(pr,q('jc'))
  jc.set(q('val'),'center')
  for r in cap.findall(q('r')):E.SubElement(r.find(q('rPr')),q('sz'),{q('val'):'19'})
  figures.append(caption);continue
 if line.startswith('|') and i<len(lines) and re.match(r'^\|[\s:|-]+\|?$',lines[i]):
  cells=lambda s:[x.strip() for x in s.strip().strip('|').split('|')]
  headers=cells(line);i+=1;rows=[]
  while i<len(lines) and lines[i].lstrip().startswith('|'):
   values=cells(lines[i]);assert len(values)==len(headers),(headers,values)
   rows.append(values);i+=1
  table(headers,rows);continue
 if line.startswith('```'):
  code=[]
  while i<len(lines) and not lines[i].startswith('```'):code.append(lines[i]);i+=1
  i+=1;paragraph('\n'.join(code));continue
 if re.match(r'^[-*] ',line) or re.match(r'^\d+\. ',line):
  item=re.sub(r'^[-*] ','• ',line)
  while i<len(lines) and lines[i].startswith('  '):item+=' '+lines[i].strip();i+=1
  paragraph(item);continue
 buf=[line]
 while i<len(lines) and lines[i].strip() and not re.match(r'^(#|\||!\[|---|[-*] |\d+\. )',lines[i]):buf.append(lines[i].strip());i+=1
 paragraph(' '.join(buf))
# Common references and appendices retain the Part 1 content and unsigned contributions.
for e in tail:body.insert(len(body)-1,e)
# Disclose this actual revision, without claiming external Figma or test execution.
ai_heading=next(e for e in body if text(e)=='Appendix B: Generative AI Usage Log')
ai_note=deepcopy(template[26]);rich(ai_note,'OpenAI Codex, 6 November 2026: extended the retained Part 1 course-template report with Part 2; reconciled FR-P4, A4/A5, pricing precision and payment outcomes; checked rendered pages and package fidelity. Figma publication, live presentation and application tests are not claimed by this report revision.')
body.insert(list(body).index(ai_heading)+1,ai_note)
rtm=next(e for e in body if e.tag==q('tbl') and text(e).startswith('IDUse caseDesign elementCode componentTest IDs'))
for spacing in rtm.findall('.//w:pPr/w:spacing',NS):spacing.set(q('after'),'0')
# Give every heading/figure an unambiguous bookmark; preserve existing Part 1 bookmarks.
headings=[]
for idx,e in enumerate(body):
 if e.tag!=q('p'):continue
 style=e.find('w:pPr/w:pStyle',NS)
 if style is None or not re.fullmatch('Heading[123]',style.get(q('val'))):continue
 title=text(e);key='course_h_'+str(len(headings));bid=str(5000+len(headings))
 for tag in ['bookmarkStart','bookmarkEnd']:
  for n in e.findall(q(tag)):e.remove(n)
 e.insert(1,E.Element(q('bookmarkStart'),{q('id'):bid,q('name'):key}));e.append(E.Element(q('bookmarkEnd'),{q('id'):bid}))
 headings.append({'title':title,'key':key,'level':int(style.get(q('val'))[-1])})
for idx,caption in enumerate(figures):
 e=next(e for e in body if e.tag==q('p') and text(e)==caption);key='course_fig_'+str(idx);bid=str(6000+idx)
 e.insert(1,E.Element(q('bookmarkStart'),{q('id'):bid,q('name'):key}));e.append(E.Element(q('bookmarkEnd'),{q('id'):bid}))
 p=deepcopy(template[34].find('w:sdtContent/w:p',NS));clear(p);body.insert(list(body).index(list_heading)+1+idx,p)
 lof.append((p,caption,key))

def field(p,code,visible):
 for tag,val in [('fldChar','begin'),('instrText',code),('fldChar','separate'),('t',str(visible)),('fldChar','end')]:
  n=E.SubElement(E.SubElement(p,q('r')),q(tag))
  if tag=='fldChar':n.set(q('fldCharType'),val)
  else:n.text=val

def entry(p,title,key,page):
 clear(p);link=E.SubElement(p,q('hyperlink'),{q('anchor'):key,q('history'):'1'})
 E.SubElement(E.SubElement(link,q('r')),q('t')).text=title
 E.SubElement(E.SubElement(link,q('r')),q('tab'))
 field(link,' PAGEREF '+key+' \\h ',page)

def update(pages):
 for n in list(toc_content):toc_content.remove(n)
 for idx,h in enumerate(headings):
  p=deepcopy(template[34].find('w:sdtContent/w:p',NS));entry(p,h['title'],h['key'],pages.get(h['title'],0))
  p.find('w:pPr/w:pStyle',NS).set(q('val'),'TOC'+str(h['level']))
  E.SubElement(p.find(q('pPr')),q('spacing'),{q('before'):'0',q('after'):'0',q('line'):'220',q('lineRule'):'auto'})
  if idx==0:
   r=E.Element(q('r'));E.SubElement(r,q('fldChar'),{q('fldCharType'):'begin'});p.insert(1,r)
   r=E.Element(q('r'));E.SubElement(r,q('instrText')).text=' TOC \\o "1-3" \\h ';p.insert(2,r)
   r=E.Element(q('r'));E.SubElement(r,q('fldChar'),{q('fldCharType'):'separate'});p.insert(3,r)
  if idx==len(headings)-1:E.SubElement(E.SubElement(p,q('r')),q('fldChar'),{q('fldCharType'):'end'})
  toc_content.append(p)
 for p,cap,key in lof:entry(p,cap,key,pages.get(cap,0))

# First save via python-docx only to obtain drawing relationships/media; preserve opaque baseline parts.
output=OUT/(NAME+'.docx');intermediate=TMP/'assembled.docx'
update({});doc.save(intermediate)
with ZipFile(intermediate) as z:generated={n:z.read(n) for n in z.namelist()}
allowed={'word/document.xml','word/_rels/document.xml.rels','[Content_Types].xml','docProps/core.xml'}
core=E.fromstring(original['docProps/core.xml'])
for node in core:
 if E.QName(node).localname=='title':node.text='TeamG4 SaigonBite — Parts 1 and 2'
generated['docProps/core.xml']=E.tostring(core,xml_declaration=True,encoding='UTF-8',standalone=True)

def save():
 generated['word/document.xml']=E.tostring(doc._element,xml_declaration=True,encoding='UTF-8',standalone=True)
 with ZipFile(output,'w',ZIP_DEFLATED) as z:
  for name,value in original.items():z.writestr(name,generated[name] if name in allowed else value)
  for name,value in generated.items():
   if name not in original:
    assert name.startswith('word/media/'),name
    z.writestr(name,value)

previous=None
for iteration in range(1,5):
 save();qa=TMP/f'qa-{run}-{iteration}'
 subprocess.run([sys.executable,str(SKILL/'render_docx.py'),str(output),'--output_dir',str(qa),'--emit_pdf'],check=True)
 pdf=qa/(NAME+'.pdf');reader=PdfReader(pdf);pages={}
 def walk(items):
  for item in items:
   if isinstance(item,list):walk(item)
   else:pages[item.title]=reader.get_destination_page_number(item)+1
 walk(reader.outline)
 for cap in figures:
  # Captions are rendered as text, not heading bookmarks. Search after the figure list.
  target=re.sub(r'\s+','',cap)
  hits=[i+1 for i,page in enumerate(reader.pages) if target in re.sub(r'\s+','',page.extract_text())]
  assert hits,('Missing caption',cap)
  pages[cap]=hits[-1]
 assert all(h['title'] in pages for h in headings),('Missing heading',pages)
 if pages==previous:break
 previous=pages;update(pages)
else:raise AssertionError('TOC did not converge')
final=OUT/(NAME+'.pdf');final.write_bytes(pdf.read_bytes())
norm=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
rendered=norm(' '.join(page.extract_text() for page in reader.pages))
for cell in expected_cells:
 assert norm(cell.replace('`','').replace('**','')) in rendered,('Missing table cell in PDF',cell)
with ZipFile(output) as z:
 for name,value in original.items():
  if name not in allowed:assert z.read(name)==value,('Template package changed',name)
 assert E.tostring(doc._element.body.find(q('sectPr')))==E.tostring(E.fromstring(original['word/document.xml']).find('w:body/w:sectPr',NS))
assert hashlib.sha256(REF.read_bytes()).hexdigest()==reference_hash
report={'pages':len(reader.pages),'figures':len(figures),'headings':pages,'docx':str(output),'pdf':str(final),'qa_dir':str(qa),'template_sha256':reference_hash,'base_sha256':hashlib.sha256(BASE.read_bytes()).hexdigest(),'preserved_parts':len(original)-len(allowed)}
(OUT/'SaigonBite_Part2.pdf').write_bytes(final.read_bytes())
for suffix in ['.pdf','.docx']:
 (ROOT.parent/(NAME+suffix)).write_bytes((OUT/(NAME+suffix)).read_bytes())
(TMP/'build-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(report,ensure_ascii=False,indent=2))
