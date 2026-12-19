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
prompts=re.findall(r'<p class="prompt">(.*?)</p>',(root/'index.html').read_text())
assert len(prompts)==2
for prompt,i in zip(prompts,cat['investigations']):
    assert base+'AGENT-GUIDE.html' in prompt and i['files'] in prompt
    index=(root/i['files_markdown'].split('/')[-1]).read_text()
    assert i['guide'] in index and i['manifest'] in index and i['evidence'] in index
    before,after=index.split('## After recording')
    assert not re.search(r'/[^/ ]*assessment[^/ ]*\.json',before) and 'assessment' in after
    assert i['read'] in pages['index.html'].hrefs
    assert 'Verdict</small>' not in (root/i['evidence'].split('/')[-1]).read_text()
assert sum((root/f).read_text().count('<summary>Evidence · ') for f in pages)==188
print(len(pages),'HTML pages, internal links, two prompt routes and 188 evidence displays passed')
for i in cat['investigations']+cat['sources']:
    assert re.fullmatch('sha256:[0-9a-f]{64}',i['manifest_digest'])
srl=cat['investigations'][1]
for name in ['index.html','sarcalumenin.html','AGENT-GUIDE.md','sarcalumenin-files.md']:
    s=(root/name).read_text()
    assert srl['hypothesis_source']['url'] in s and 'Claude Conjectures' in s
first,last=(root/'sarcalumenin-files.md').read_text().split('## After recording')
for n in ('claude_data_survey_srl_protein_v1.json','claude_data_ot_target_srl_v1.json'):
    assert n not in first and n in last
print('Manifest metadata, attribution and independent reading order passed')
# Traverse only static HTML, starting with the two URLs in each prompt.
for prompt,i in zip(prompts,cat['investigations']):
    targets=re.findall(r'https://dexterpratt.github.io/sax/[A-Za-z0-9-]+\.html',prompt)
    assert len(targets)==2 and i['files'] in targets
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
