"""No-JavaScript smoke checks for the December SAX demonstration."""
import json,re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin,urlsplit
root=Path('docs')
base='https://dexterpratt.github.io/sax/'
class Links(HTMLParser):
    def __init__(self,f):
        super().__init__()
        self.ids=set();self.hrefs=[]
        self.feed(f.read_text())
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if 'id'in d:
            assert d['id'] not in self.ids
            self.ids.add(d['id'])
        for key in ('href','src'):
            if key in d:self.hrefs.append(d[key])
pages={str(f.relative_to(root)):Links(f) for f in root.rglob('*.html')}
for f,doc in pages.items():
    for h in doc.hrefs:
        u=urljoin(base+f,h)
        if not u.startswith(base):continue
        parts=urlsplit(u);path=parts.path[5:]
        if not path or path.endswith('/'):path+='index.html'
        assert (root/path).is_file(),(f,h)
        if parts.fragment and path!='reader/index.html':assert parts.fragment in pages[path].ids,(f,h)
cat=json.loads((root/'catalog.json').read_text())
prompts=re.findall(r'<p class="prompt">([^<]*)</p>',(root/'index.html').read_text())
assert len(prompts)==4
from xml.etree import ElementTree
mapped={x.text for x in ElementTree.parse(root/'sitemap.xml').iterfind('.//{*}loc')}
assert mapped=={base+f.removesuffix('index.html') for f in pages}
assert 'Sitemap: '+base+'sitemap.xml' in (root/'robots.txt').read_text()
for slug,first,second in zip(['sox5','sarcalumenin'],prompts[::2],prompts[1::2]):
    a,b=[set(stage.splitlines()[1:]) for stage in (first,second)]
    assert a.isdisjoint(b) and base+slug+'.html' in a and base+slug+'-review.html' in b
    assert all(u.startswith(base) and u[len(base):] in pages for u in a|b)
    assert not any(any(x in u for x in ('review','assessment','pathway','survey','ot_target','results','arguments/sarcalumenin-')) for u in a)
    for stem in (slug,slug+'-files'):
        assert second in (root/(stem+'.html')).read_text()
    if slug=='sox5':
        assert len(a)==2 and len(b)==4
    else:
        assert base+'claude_data_ot_signals_rs58255304_v1.html' in a
        assert base+'independent-review.html' in b
    print(slug,len(a),'evidence URLs and',len(b),'comparison URLs')
sox5_comparison=prompts[1];prompts=prompts[::2]
for prompt,i in zip(prompts,cat['investigations']):
    assert base+'AGENT-GUIDE.html' in prompt and i['evidence'] in prompt
    index=(root/i['files_markdown'].split('/')[-1]).read_text()
    assert i['guide'] in index and i['manifest'] in index and i['evidence'] in index
    before,after=index.split('## After recording')
    assert not re.search(r'/[^/ ]*assessment[^/ ]*\.json',before) and 'assessment' in after
    assert i['read'] in pages['index.html'].hrefs
    assert 'Verdict</small>' not in (root/i['evidence'].split('/')[-1]).read_text()
assert sum((root/f).read_text().count('<summary>Ground · ') for f in pages)==188
print(len(pages),'HTML pages, internal links, two prompt routes and 188 evidence displays passed')
for i in cat['investigations']+cat['sources']:
    assert re.fullmatch('sha256:[0-9a-f]{64}',i['manifest_digest'])
srl=cat['investigations'][1]
for name in ['index.html','sarcalumenin.html','AGENT-GUIDE.md','sarcalumenin-files.md']:
    s=(root/name).read_text()
    assert srl['hypothesis_source']['url'] in s and 'Claude Conjectures' in s
first,last=(root/'sarcalumenin-files.md').read_text().split('## After recording')
for n in ('claude_analysis_survey_srl_protein_v1.json','claude_data_survey_srl_protein_v1.json','claude_data_ot_target_srl_v1.json'):
    assert n not in first and n in last
print('Manifest metadata, attribution and independent reading order passed')
# Check the complete evidence indexes separately.
for prompt,i in zip(prompts,cat['investigations']):
    route=pages[i['files'][len(base):]]
    assert i['guide'] in route.hrefs and i['evidence'] in route.hrefs
    assert i['review'] in route.hrefs
    for group in [i]+[x for x in cat['sources'] if x['id'] in i['source_ids']]:
        assert group['manifest_html'] in route.hrefs
        manifest=pages[group['manifest_html'][len(base):]]
        for h in manifest.hrefs:
            if h.endswith('.json') and 'raw.githubusercontent.com' in h:
                n=h.rsplit('/',1)[1][:-5]
                if n=='manifest':continue
                assert any(x.endswith('/'+n+'.html') or ('_model_' in n and x.endswith('/pathway.html')) for x in route.hrefs),n
for f in pages:
    if f.startswith('reader/'):continue
    assert '<script' not in (root/f).read_text() or f=='index.html'
print('Both agent routes include all members as static HTML')

# Re-read the emitted HTML tables as text and compare with the original CSV.
import subprocess,csv,io
revision=srl['manifest'].split('/')[5]
class Rows(HTMLParser):
 def __init__(self):
  super().__init__();self.rows=[];self.cell=None
 def handle_starttag(self,tag,attrs):
  if tag=='tr':self.rows.append([])
  if tag in ['td','th']:self.cell=''
 def handle_data(self,s):
  if self.cell is not None:self.cell+=s
 def handle_endtag(self,tag):
  if tag in ['td','th']:self.rows[-1].append(self.cell);self.cell=None
def read(f):
 t=Rows();t.feed(f.read_text());return t.rows
count=0;tables=0;cells=0
for p in Path('docs').glob('claude_data_*_v1.html'):
 name=p.stem
 d=json.loads(subprocess.check_output(['git','-C','../sal-investigations','show',revision+':investigations/sarcalumenin-conjecture-281/'+name+'.json']))
 rows=read(p)
 for c in d['objects']:
  if c['type']!='Content' or not c.get('groundable'):continue
  field=c['name'];orig=list(csv.reader(io.StringIO(d['artifact'][field])))
  if len(orig)>101:
   for k in range(1,len(orig),100):
    assert read(Path('docs')/(name+'-'+field+'-'+str(k)+'.html'))==[orig[0]]+orig[k:k+100]
  else:
   assert rows[:len(orig)]==orig,(field,name)
   rows=rows[len(orig):]
  count+=len(orig)-1;tables+=1;cells+=sum(map(len,orig[1:]))
 assert not rows,name
print(tables,'tables,',count,'rows and',cells,'cells match original CSV')
first,after=(root/'sox5-files.md').read_text().split('## After recording')
for source in ('ghosh','response','assessment'):
    assert source+'.json' not in first and source+'.json' in after
    assert source+'.' not in (root/'sox5.html').read_text().replace(sox5_comparison,'')
for fragment in ('ghosh.html#assay','ghosh.html#result','response.html#verdict'):
    assert any(fragment in f.read_text() for f in (root/'arguments').rglob('*.html'))
case='independent-review.html'
assert case in pages['index.html'].hrefs
assert case not in pages['sarcalumenin.html'].hrefs
row_links=[h for h in pages[case].hrefs if '#signals-row-' in h]
assert len(row_links)==len(set(row_links))==13
assert 'remains untested' in (root/case).read_text()
landing=(root/'index.html').read_text()
assert landing.index('href="independent-review.html"') < landing.index('id="investigations"') < landing.index('class="cases"')
assert 'href="#investigations"' in landing
assert 'Check the source signals across cohorts' not in landing
assert landing.count('<details><summary>Collection and source files')==2
