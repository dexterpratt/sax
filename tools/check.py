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
    assert base+'AGENT-GUIDE.md' in prompt and i['files'] in prompt
    index=(root/i['files'].split('/')[-1]).read_text()
    assert i['guide'] in index and i['manifest'] in index and i['evidence'] in index
    before,after=index.split('## After recording')
    assert not re.search(r'/[^/ ]*assessment[^/ ]*\.json',before) and 'assessment' in after
    assert i['read'] in pages['index.html'].hrefs
    assert 'Verdict</small>' not in (root/i['evidence'].split('/')[-1]).read_text()
assert sum((root/f).read_text().count('<summary>Evidence · ') for f in pages)==188
print(len(pages),'HTML pages, internal links, two prompt routes and 188 evidence displays passed')
