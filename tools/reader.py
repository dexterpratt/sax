"""Build static pages for the two December demonstrations from their pinned catalog.
Run python3 tools/reader.py in sax with sibling clones of both evidence repositories.
Uses read-only git show. Requires Pandoc for Markdown rendering. No network required. Codex, December 2026.
"""
import json, csv, io, subprocess, hashlib, re
from pathlib import Path
from html import escape as e
from urllib.parse import urljoin,quote
out=Path('docs')
home='https://dexterpratt.github.io/sax/'
cat=json.loads((out/'catalog.json').read_text())
file_hashes={}; sizes={}
def fetch(url,sha=None):
    repo,rev,path=url.removeprefix('https://raw.githubusercontent.com/dexterpratt/').split('/',2)
    assert repo in ('sal-investigations','sax-library') and re.fullmatch('[a-f0-9]{40}',rev)
    b=subprocess.check_output(['git','-C','../'+repo,'show',rev+':'+path])
    sizes[url]=len(b)
    file_hashes[url]='sha256:'+hashlib.sha256(b).hexdigest()
    if sha: assert 'sha256:'+hashlib.sha256(b).hexdigest()==sha
    return json.loads(b)
docs={}; urls={}; paths={}; items={}; members={}
for item in cat['investigations']+cat['sources']:
    uri=item['manifest'];m=fetch(uri); item['manifest_digest']=file_hashes[uri]; ident=item['id']
    assert m['artifact']['collection_id']==item['collection_id']
    item['read']=home+'reader/?manifest='+quote(uri,safe='')
    item['title']={'sox5':'SOX5 · a drug response comparison','sarcalumenin-conjecture-281':'Sarcalumenin · conjecture 281','pmid-40274769':'Ghosh et al. · SOX5 and PARP inhibitors'}.get(ident,m['artifact'].get('title',ident))
    if ident=='sox5':item['question']='Does a combination response establish a DNA repair mechanism?'
    if ident=='sarcalumenin-conjecture-281':
        item.update(title='Sarcalumenin · testing Anthropic’s Claude Conjectures #281',hypothesis_source={'catalog':'Claude Conjectures','publisher':'Anthropic','series':'Genome Gazing','number':281,'url':'https://conjectures.claude.com/genome-gazing/281'})
        item['question']='Does a common SRL variant change the long form of sarcalumenin in muscle?'
    items[ident]=item; members[ident]=[]
    for obj in m['objects']:
        if obj['type']!='Member':continue
        name=obj['name'];url=urljoin(uri,obj['locations'][0])
        d=fetch(url,obj['digest']);a=d['artifact']
        assert name==a['name']==obj['target_name'] and name not in docs
        assert urljoin(url,a['manifest_uri'])==uri and a['collection_id']==item['collection_id']
        docs[name]=d;urls[name]=url;members[ident].append(name)
        paths[name]='arguments/'+ident+'/'+name+'.html' if a['type']=='Argument' else ('pathway.html' if a['type']=='Model' else name+'.html')
def link(h,t):return f'<a href="{e(h)}">{e(t)}</a>'
def art(n):return docs[n]['artifact']
def obj(n,k):return next(x for x in docs[n]['objects'] if x['name']==k)
def table(n,p):return list(csv.DictReader(io.StringIO(art(n)[p])))
origin_url='https://conjectures.claude.com/genome-gazing/281'
origin='<p class="origin">Hypothesis from '+link(origin_url,'Anthropic’s Claude Conjectures · Genome Gazing #281')+'. The SAX investigation assesses that proposal separately.</p>'
def page(path,label,title,body):
    if label.startswith('Sarcalumenin') and 'Source extraction' not in label:body=origin+body
    if path=='pathway.html' or label=='Sarcalumenin / Investigator judgment':
        body='<section><strong>Correction to the published interpretation</strong><p>Which variant drives the splicing signal remains unresolved. The original argument omitted eight of thirteen skeletal-muscle signal sets. The QRS comparison confirms direction only. The original judgments appear below for audit.</p>'+link('sarcalumenin-results.html#known-errors-in-the-published-files','Review corrections and evidence')+'</section>'+body
    if path.startswith('arguments/'):
        def local(match):
            href=match[1]
            if href.startswith(('#','https://')):return match[0]
            return 'href="../../'+href+'"'
        body=re.sub('href="([^"]+)"',local,body)
    body=re.sub(r'(</(?:small|h[1-4]|p|code|blockquote|summary|section|article|details)>)(?=\S)',r'\1 ',body)
    (out/path).parent.mkdir(exist_ok=True,parents=True)
    prefix='../../' if path.startswith('arguments/') else ''
    (out/path).write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} · SAX</title><link rel="stylesheet" href="{prefix}reader.css"></head><body>
<header><a href="{prefix}./"><b>SAX</b> / Scientific Artifact Exchange</a><nav><a href="{prefix}sox5.html">SOX5</a><a href="{prefix}sarcalumenin.html">Sarcalumenin</a><a href="{prefix}../sal/">SAL ↗</a></nav></header>
<main><small>{e(label)}</small><h1>{e(title)}</h1>{body}</main>
<footer>SAX · December 2026 · <a href="https://github.com/dexterpratt/sax/issues">Report a problem</a> · <a href="{prefix}catalog.json">Catalog</a></footer></body></html>''')
model='claude_model_srl_pathway_v1'
cx={k:v for b in json.loads(art(model)['network']) for k,v in b.items()}
nodes={x['id']:x['v']['name'] for x in cx['nodes']}
def edge(x):return nodes[x['s']]+' → '+x['v']['interaction']+' → '+nodes[x['t']]
def resolve(n,addr):
    head,_,schema=addr[1:].partition('#');alias,_,prop=head.partition('.')
    ref=next((x for x in docs[n]['objects'] if x['name']==alias and x['type']=='Reference'),None)
    target=alias
    if ref:
        target=ref['target_name']
        assert urljoin(urls[n],ref['locations'][0])==urls[target]
        fetch(urls[target],ref['digest'])
    else: assert art(target)['collection_id']==art(n)['collection_id']
    a=art(target);dest=paths[target]
    if a['type']=='Argument':
        if prop and prop!='verdict':
            text=obj(target,prop)['statement'];dest+='#'+prop
        else:text=a['verdict'] if prop else a['purpose']
        if prop=='verdict':dest+='#verdict'
        return link(dest,'Read supporting argument')+'<p>'+e(text)+'</p>'
    key,_,sel=schema.partition('.')
    assert obj(target,key)['groundable']
    if sel.startswith('quote='):
        text=re.fullmatch(r'quote="(.*)"(?:&nth=\d+)?',sel,re.S)[1]
        assert text in a[prop]
    elif sel.startswith(('row=','col=')):
        opts=dict(s.split('=',1) for s in sel.split('&')); rows=table(target,prop)
        if 'row'in opts:
            idx=next(i for i,r in enumerate(rows) if next(iter(r.values()))==opts['row'])
            if len(rows)>100:dest=target+'-'+prop+'-'+str(idx//100*100+1)+'.html'
            dest+='#'+prop+'-row-'+str(idx+1)
            rows=[r for r in rows if next(iter(r.values()))==opts['row']]
            assert len(rows)==1
        text='\n'.join(' · '.join(k+' = '+v for k,v in r.items() if 'col' not in opts or k==opts['col']) for r in rows)
        assert text.strip()
        if 'col' in opts and 'row' not in opts:
            from collections import Counter
            freq=Counter(text.splitlines())
            text='Column counts ('+str(len(rows))+' rows)\n'+'\n'.join(k+' · '+str(v) for k,v in freq.items())
            dest+='#'+prop
    elif sel.startswith('edge='):
        x=next(x for x in cx['edges'] if x['id']==int(sel[5:]))
        text=edge(x)+' · '+x['v']['status'];dest='pathway.html#e'+sel[5:]
    else:text=obj(target,key)['excerpt'];dest+='#'+key
    return '<blockquote>'+e(text)+'</blockquote>'+link(dest,'Read the source artifact')
count=0
for n,d in docs.items():
    a=art(n)
    if a['type']!='Argument':continue
    sox=n in ('response','assessment')
    label=('SOX5' if sox else 'Sarcalumenin')+' / '+('Source extraction' if 'extracted_from'in a else 'Investigator judgment')
    title=a.get('title',{'response':'Drug response in resistant cells','assessment':'What the assay establishes'}.get(n,n))
    collection=next(k for k in members if n in members[k])
    body='<p>'+link(items[collection]['read']+'#a='+n,'Interactive reader (JavaScript)')+' · '+e(', '.join(a['authors']))+' · '+link(urls[n],'Artifact JSON')+'</p>'
    body+='<code>Generated from '+e(n)+'.json · '+urls[n].split('/')[5][:12]+'</code>'
    heading='Authors’ reported result' if 'extracted_from' in a else 'Investigator verdict'
    for field in ('published_by','extracted_from'):
        if field in a:body+='<code>'+field+' = '+e(a[field])+'</code>'
    for ref in d['objects']:
        if ref['type']=='Reference':
            body+='<details><summary>Reference · '+e(ref['name'])+(' → '+e(ref['target_name']) if ref['target_name']!=ref['name'] else '')+'</summary><code>'+e(ref['locations'][0])+'</code><code>'+e(ref['digest'])+'</code></details>'
    body+='<p>'+e(a['purpose'])+'</p><section id="verdict"><small>'+heading+'</small><p>'+e(a['verdict'])+'</p><p>'+e(a['rationale'])+'</p></section>'
    if 'extraction_method' in a:body+='<details><summary>Extraction scope</summary><p>'+e(a['extraction_method'])+'</p></details>'
    body+='<h2>Claims and evidence</h2>'
    for c in d['objects']:
        if c['type']!='Claim':continue
        name=c['name'];body+=f'<article id="{name}"><small>{name}</small><h3>'+e(c['statement'])+'</h3><p>'+e(c.get('scope',''))+'</p>'
        for r in d['relationships']:
            if r['source']!=name:continue
            t=obj(n,r['target'])
            if t['type']=='Ground':
                count+=1
                body+='<details id="'+t['name']+'"><summary>Ground · '+t['name']+'</summary><p>'+e(t['rationale'])+'</p>'+resolve(n,t['citation'])+'<code>'+e(t['citation'])+'</code>'
                if t.get('criterion'):body+='<p>Criterion · '+e(t['criterion'])+'</p>'
                body+='</details>'
            elif t['type']=='Claim':body+='<p>'+link('#'+t['name'],'Depends on '+t['name']+' · '+t['statement'])+'</p>'
            else:body+='<p>Assumption · '+e(t['rationale'])+'</p>'
        body+='</article>'
    page(paths[n],label,title,body)
print(count,'displayed grounds')
sox='sox5';srl='sarcalumenin-conjecture-281'
def more(n):return link(paths[n],'Read source data')+' · '+link(urls[n],'Source JSON')
def onward(path,label):return f'<a class="next" href="{path}">{label} →</a>'
def facts(rows):return '<table>'+''.join(f'<tr><th scope="row">{e(k)}</th><td>{e(v)}</td></tr>' for k,v in rows)+'</table>'
def cite(id):
    i=items[id]
    return '<details><summary>Cite this draft</summary><p>Scientific Artifact Exchange, '+e(id)+', 18 December 2026. Agent-generated working draft. Cite the '+link(i['manifest'],'versioned Manifest')+' and the specific Artifact and Ground you used. Cite the original study for its findings.</p><code>'+e(i['manifest'])+'</code></details>'
page('sox5.html','SOX5 / Evidence first','Does a change in drug response explain how DNA repair works?',f"""
<p>Ghosh and colleagues combined a treatment that reduces SOX5 with a PARP inhibitor in two drug-resistant cancer cell lines. Can Figure 2A–B alone establish whether SOX5 acts through homologous recombination, a DNA repair process?</p>
<h2>Read the experiment</h2><article><small>Figure 2A–B · assay</small><blockquote>{e(obj('ghosh','assay')['excerpt'])}</blockquote>
<small>Results · authors’ words</small><blockquote>{e(obj('ghosh','result')['excerpt'])}</blockquote>
</article>
<p>MTT is a readout of metabolic activity used to estimate cell viability. CI means combination index. The authors cite a value below one as evidence of synergy in a supplementary analysis. That analysis is outside this example. The figure and supplement remain at the journal.</p>
<section><small>Your assessment</small><h3>What did the assay measure directly?</h3>Write down the comparison, one other explanation for the result, and the additional evidence you would need to distinguish them.</section>
{onward('sox5-review.html','Compare judgments')} <p>{link('sox5-files.html','Files for agents')}</p>{cite(sox)}""")
page('sox5-review.html','SOX5 / Compare judgments','One experiment, two questions',f"""
<p>{link('sox5.html','Return to the evidence')}</p>
<p>{link('https://doi.org/10.1038/s41419-025-07660-7','Original paper')} · {link(obj('ghosh','figure2')['location'],'Figure 2')} · {more('ghosh')}</p>
<h2>What the authors reported</h2><p>{e(art('response')['verdict'])}</p>{link(paths['response'],'Inspect the extraction and its limits')}
<h2>What the investigator inferred</h2><p>{e(art('assessment')['verdict'])}. {e(art('assessment')['rationale'])}</p>
<section><small>Follow a citation</small><p><code>@response.verdict</code>uses the source Argument’s judgment. <code>@ghosh#assay</code>addresses the assay description. Trace both Grounds. How many independent experiments do they represent?</p></section>
{onward(paths['assessment'],'Trace both Grounds')}<p>{link('../sal/#GRD-3','Read the SAL citation rule')} · {link('sarcalumenin.html','Try the full investigation')}</p>""")
g='claude_data_gnomad_rs58255304_v1';p='claude_data_assum2022_srl_protein_v1'
row=next(r for r in table(g,'counts') if r['key']=='genome_all')
q=next(r for r in table(p,'summary') if r['analysis']=='pqtl')
page('sarcalumenin.html','Sarcalumenin / Evidence first','Does a common variant shorten a muscle protein?',f"""
<p>The conjecture proposes that people with two copies of a particular version of the <i>SRL</i> gene produce less of the long form of sarcalumenin, and that much of what remains is shorter. Could that also explain a small change in the heart’s electrical activity?</p>
<p>These two checks introduce the investigation. For the complete set of studies, tables and methods, use the {link('sarcalumenin-files.html','evidence index')}.</p>
<h2>How common is this genotype?</h2><article><small>gnomAD v4 · rs58255304 · genomes</small>
{facts([('Total allele count',row['an']),('Deletion copies (T)',row['ac']),('People with two deletions',row['hom_alt'])])}
<p>The reference allele (TC) is the frameshifted one. Assuming each person counted here has two called alleles at this site, how many people have two reference copies?</p>
{more(g)}</article>
<h2>Which protein was measured?</h2><article><small>Human right atrial tissue · protein abundance</small>
<p>Inspect the atrial tissue data. Which variants and protein forms were measured? What comparison would the conjecture require?</p>{more(p)}</article>
<section><small>Your assessment</small><p>Judge the frequency, protein and cardiac claims separately. For a full review, inspect the {link('sarcalumenin-files.html','data, methods and literature')} before opening the investigator’s findings.</p></section>
{onward('sarcalumenin-review.html','After your judgment · compare answers')}{cite(srl)}""")
page('sarcalumenin-review.html','Sarcalumenin / Route B','Compare your judgment with the investigation',f"""
<p>Use this route after writing down your own conclusions. {link('sarcalumenin.html','Return to the question')}</p>
<ol><li>{link(paths['claude_arg_conjecture_281_assessment_v1'],'Read the assessment')} and follow the supporting Arguments to their evidence.</li>
<li>{link('pathway.html','Inspect the pathway')} and check which qualifications the diagram leaves out.</li>
<li>{link('sarcalumenin-results.html','Review results and corrections')} and consult the {link('sarcalumenin-guide.html','case guide')} for the history of the investigation.</li></ol>
<h2>How common is the genotype?</h2><details><summary>Check the calculation</summary><p>151,968 ÷ 2 gives 75,984 people. Of these, 24,102 have two deletion copies. Another 82,788 − (2 × 24,102) = 34,584 have one. That leaves 75,984 − 24,102 − 34,584 = 17,298 with two reference copies, or 22.8% of the sample.</p></details>
<p>{link('independent-review.html','Case study · What an independent reader caught')}</p>""")
body='<p>'+link(items[srl]['read']+'#a='+model,'Open the interactive pathway diagram')+' · '+link('sarcalumenin.html','Return to evidence')+' · '+link(paths['claude_arg_conjecture_281_assessment_v1'],'Full assessment')+' · '+link(urls[model],'Model JSON')+'</p><p>Each relationship below carries the investigator’s confidence and qualifications. Follow the supporting argument to inspect the evidence behind that step.</p>'
for x in cx['edges']:
    v=x['v']
    body+=f'<article id="e{x["id"]}"><small>Edge {x["id"]} · {e(v["status"])}</small><h3>{e(edge(x))}</h3><p>{e(v.get("note",""))}</p>'+link(paths[v['justified_by'][1:]],'Why this relationship?')+'</article>'
page('pathway.html','Sarcalumenin / Compare judgments','From genetic variation to cardiac traits',body)
for case,slug in [(sox,'sox5'),(srl,'sarcalumenin')]:
    i=items[case]
    sources=[x['id'] for x in cat['sources'] if (x['id']=='pmid-40274769')==(case==sox)]
    i.setdefault('guide_markdown',i['guide'])
    i.update(guide=home+slug+'-guide.html',files_markdown=home+slug+'-files.md')
    i.update(evidence=home+slug+'.html',files=home+slug+'-files.html',review=home+('sox5-review.html' if case==sox else 'sarcalumenin-review.html'),source_ids=sources)
    lines=['# '+slug.upper()+' · evidence index','',f'[Read the question]({i["evidence"]}) · [Case guide]({i["guide"]}) · [Investigation Manifest]({i["manifest"]})','',
           'Start with the question and source material. Keep the original authors’ interpretation distinct from your own. Record what each observation measures and what it cannot establish. Do not open the investigator review until you have recorded your judgment.']
    if case==srl:lines[1:1]=['',f'Hypothesis from [Anthropic’s Claude Conjectures · Genome Gazing #281]({origin_url}). The SAX investigation is a separate assessment.']
    if case==sox:
        lines[2]=lines[2].split(' · [Investigation')[0].replace('[Case guide]', '[Case guide without answers]')
        lines[4]='Record your answer before opening any sources below.'
        lines+=['','Use only the two passages on the question page for the first judgment. The publication JSON includes the abstract and the source Argument includes the authors’ conclusion. Open them afterwards to check your reading.','','## After recording your own judgment','',f'[Compare judgments]({i["review"]}) · [Investigation Manifest]({i["manifest"]})']
    if case==srl:lines[6:]=['Read the case guide first. Start with the count and signal tables. The locus summary is derived. Consult the full credible sets only to check details. Defer the protein survey and target description to the audit because they contain investigator interpretations.']
    delayed=[]
    if case==srl:
        sources=['claude-conjectures-281',case,'pmid-15569689','pmid-18006473','pmid-19502553']
        lines+=['',f'[Column glossary]({i["guide"]}#columns-that-need-explaining) · Sizes below refer to the original JSON. The HTML renderings vary in size. Read the method descriptions without running the programs.']
    for key in sources if case==srl else sources+[case]:
        group=members[key]
        if key==srl:
            order=['gnomad_rs58255304','ot_signals_rs58255304','assum2022_srl_protein','1kg_srl_haplotypes','srl_locus_summary','ot_credible_sets_srl']
            group=sorted(group,key=lambda n:next((k for k,t in enumerate(order) if n=='claude_data_'+t+'_v1'),99))
        if key=='claude-conjectures-281':group=sorted(group,key=lambda n:'cardiac' in n)
        if key==case and case==sox:continue
        lines+=['','## '+key,'',f'[Manifest]({items[key]["manifest"]})','']
        for kind in ('ScientificPublication','Argument','Data','Analysis'):
            for n in group:
                a=art(n)
                if a['type']!=kind or (kind=='Argument' and key==case):continue
                what='Derived data' if a.get('produced_by') else 'Source interpretation' if kind=='Argument' else kind
                title=a.get('title',n).replace('[','(').replace(']',')')
                destination=delayed if n in ('claude_analysis_survey_srl_protein_v1','claude_data_survey_srl_protein_v1','claude_data_ot_target_srl_v1') else lines
                destination.append(f'- {what} · [{title}]({urls[n]}) · {sizes[urls[n]]/1000:.1f} kB')
    if case==sox:lines+=['','## Investigator assessment','']
    else:lines+=['','## After recording your own judgment','',f'[Compare judgments]({i["review"]})','']
    if case==srl:
        lines+=[f'1. [Assessment]({home+paths["claude_arg_conjecture_281_assessment_v1"]}) and supporting Arguments',f'2. [Pathway]({home}pathway.html)',f'3. [Results and corrections]({home}sarcalumenin-results.html)','','### Supporting files','']
    lines+=delayed
    if case==srl:lines+=['',f'[Known errors and updated results]({home}sarcalumenin-results.html#known-errors-in-the-published-files)','']
    for n in members[case]:
        if art(n)['type']=='Argument':lines.append(f'- [{art(n).get("title",n)}]({urls[n]})')
    (out/(slug+'-files.md')).write_text('\n'.join(lines)+'\n')
(out/'catalog.json').write_text(json.dumps(cat,indent=2)+'\n')

# A same-host route for readers limited to static HTML. Always preserve the
# canonical URLs separately. HTML is a rendering, never the bytes to hash.
def pinned_text(url):
    repo,rev,path=url.removeprefix('https://raw.githubusercontent.com/dexterpratt/').split('/',2)
    assert repo=='sal-investigations' and re.fullmatch('[a-f0-9]{40}',rev)
    return subprocess.check_output(['git','-C','../'+repo,'show',rev+':'+path],text=True)

def markdown_page(stem,md,source=None):
    (out/(stem+'.md')).write_text(md)
    title=md.splitlines()[0].lstrip('# ')
    html=subprocess.check_output(['pandoc','-f','gfm','-t','html5','--wrap=none'],input=md.partition('\n')[2],text=True)
    for url,path in mirrors.items():
        html=html.replace('href="'+e(url)+'"', 'href="'+home+path+'"')
    label='Evidence index' if stem.endswith('-files') else 'Results' if stem.endswith('-results') else 'Agent guide'
    if label=='Evidence index':
        html='<p>These pages display the published evidence. To verify file integrity, compare the original JSON files with the digests in the Manifest.</p>'+html
    elif label=='Agent guide':
        html+='<p>For HTML-only reviews, report “original digests not verified.”</p>'
    html=html.replace('href="RESULTS.md"', 'href="sarcalumenin-results.html"')
    html=html.replace('<table>', '<div class="data"><table>').replace('</table>','</table></div>')
    links=link(stem+'.md','Markdown')+(' · '+link(source,'Original guide or results (separately versioned from the scientific record)') if source else '')
    if source:links+='<br>Documentation revision '+source.split('/')[5][:12]+' · Investigation Manifest revision '+items[sox if stem.startswith('sox5') else srl]['manifest'].split('/')[5][:12]
    page(stem+'.html','Scientific Artifact Exchange / '+label,title,html+'<hr><p>'+links+'</p>')

mirrors={url:paths[n] for n,url in urls.items()}
for ident,entry in items.items():
    route='manifest-'+ident+'.html'
    mirrors[entry['manifest']]=route
    entry['manifest_html']=home+route
    body='<p>Versioned collection · '+link(entry['manifest'],'Original Manifest JSON')+'</p><code>'+e(entry['collection_id'])+'<br>'+entry['manifest_digest']+'</code><h2>Members</h2>'
    for n in members[ident]:
        a=art(n)
        body+='<article><small>'+e(a['type'])+'</small><h3>'+link(paths[n],a.get('title',n))+'</h3><code>'+n+'<br>'+file_hashes[urls[n]]+'</code>'+link(urls[n],'Original JSON')+'</article>'
    page(route,'SAX / Manifest',entry['title'],body)
    for n in members[ident]:
        a=art(n);kind=a['type']
        if kind in ('Argument','Model'):continue
        body='<p>'+link(route,'Collection and digests')+' · '+link(urls[n],'Pinned JSON')+'</p><code>'+n+'</code>'
        if kind=='Data':
            body+='<p>'+link('sarcalumenin-guide.html#columns-that-need-explaining','Column glossary')+' · '+link('sarcalumenin-files.html','Evidence index')+'</p>'
        if kind=='ScientificPublication':
            body+='<p>Selected text only. '+e(', '.join(a['authors']))+'</p>'
        def local_citation(m):
            return link(paths[m[2]],m[1]) if m[2] in paths else m[0]
        for field in ('description','procedure','import_method'):
            if field in a:body+='<h2>'+field.replace('_',' ').capitalize()+'</h2><p class="lines">'+re.sub(r'\[([^\]]+)\]\(@([\w-]+)\)',local_citation,e(a[field]))+'</p>'
        if kind=='Analysis':
            for alias in a.get('inputs',[]):
                target=alias[1:].split('.')[0]
                if target in paths:body+='<p>Input · '+link(paths[target],target)+'</p>'
            if 'text' in a:body+='<h2>Recorded program</h2><pre>'+e(a['text'])+'</pre>'
        elif kind=='ScientificPublication':
            if 'text' in a:body+='<h2>Source text held</h2><div class="lines">'+e(a['text'])+'</div>'
            for x in docs[n]['objects']:
                if 'excerpt' in x:body+='<article id="'+e(x['name'])+'"><small>'+e(x['name'])+'</small><p>'+e(x['description'])+'</p><blockquote>'+e(x['excerpt'])+'</blockquote></article>'
        elif kind=='Data':
            for co in docs[n]['objects']:
                if co['type']!='Content' or not co.get('groundable'):continue
                key=co['name'];rows=list(csv.reader(io.StringIO(a[key])))
                head=rows.pop(0)
                body+='<h2 id="'+key+'">'+e(key)+'</h2><p>'+e(co['description'])+'</p>'
                for start in range(0,len(rows),100):
                    subset=rows[start:start+100]
                    markup='<div class="data" tabindex="0"><table><thead><tr>'+''.join('<th scope="col">'+e(v)+'</th>' for v in head)+'</tr></thead><tbody>'
                    for pos,row in enumerate(subset,start+1):
                        assert len(row)==len(head)
                        markup+='<tr id="'+key+'-row-'+str(pos)+'">'+''.join('<td>'+e(v)+'</td>' for v in row)+'</tr>'
                    markup+='</tbody></table></div>'
                    if len(rows)>100:
                        fn=n+'-'+key+'-'+str(start+1)+'.html'
                        label=key+' · rows '+str(start+1)+'–'+str(start+len(subset))
                        page(fn,'SAX / Data',label,link(paths[n],'Back to dataset')+'<p>'+e(co['description'])+'</p>'+markup)
                        body+='<p>'+link(fn,label)+'</p>'
                    else:body+=markup
        page(paths[n],'SAX / '+kind,a.get('title',n),body)
for i,slug in zip([items[sox],items[srl]],['sox5','sarcalumenin']):
    guide=i['guide_markdown'];mirrors[guide]=slug+'-guide.html'
    md=pinned_text(guide)
    if slug=='sox5':
        md=md.replace('Read [the extracted Argument]', 'Open [Compare judgments]('+i['review']+'). Read [the extracted Argument]')
        md=md.replace('[the publication excerpts]('+urls['ghosh']+')','[the two passages]('+home+'sox5.html)').replace('Read [the extracted Argument]', 'Now inspect [the publication excerpts including the abstract]('+urls['ghosh']+'). Read [the extracted Argument]').replace('[assessment.json]', '[the assessment]').replace('via the Reference locations','via their source links')
        md=md.replace('](assessment.json)',']('+urls['assessment']+')').replace('](manifest.json)',']('+i['manifest']+')')
    else:
        md=md.replace('Every link is pinned to a commit.', 'Use the [ordered evidence index]('+i['files']+') for the HTML route. The sizes in these tables refer to the pinned source files.').replace('Enough for the question is the first five (about 38 KB).','Begin with the first four datasets. Defer the Open Targets target description and protein survey notes until Route B.').replace('its figures need JavaScript','its figures need JavaScript. If access fails, use the quoted passages below and report the limitation')
        result=urljoin(guide,'RESULTS.md')
        markdown_page('sarcalumenin-results',pinned_text(result),result)
    markdown_page(slug+'-guide',md,guide)
    markdown_page(slug+'-files',(out/(slug+'-files.md')).read_text())
markdown_page('AGENT-GUIDE',(out/'AGENT-GUIDE.md').read_text())
(out/'catalog.json').write_text(json.dumps(cat,indent=2,ensure_ascii=False)+'\n')

# Keep the worked critique separate from the evidence-first route.
signals='claude_data_ot_signals_rs58255304_v1'
splicing='claude_arg_srl_splicing_variant_v1'
muscle=[(i,r) for i,r in enumerate(table(signals,'signals'),1) if 'skeletal' in r['tissue'] and r['gene']=='SRL']
assert len(muscle)==13
kinds={'eqtl':'Expression','sqtl':'Splicing','tuqtl':'Transcript usage'}
rows=''
for i,r in sorted(muscle,key=lambda pair:-float(pair[1]['pip_rs58255304'])):
    anchor=link(paths[signals]+'#signals-row-'+str(i),'Row '+str(i))
    rows+=f"<tr><td>{anchor}</td><td>{e(r['project'])}</td><td>{kinds[r['study_type']]}</td><td>{e(r['lead_rsid'])}</td><td>{e(r['pip_rs58255304'])}</td></tr>"
page('independent-review.html','Case study / Independent review','The eight signals the argument left out',f"""
<p>An agent reviewing the sarcalumenin investigation found a reason to change a scientific conclusion without collecting any new data. It compared the evidence cited in one Argument with the full table that the investigator had already published.</p>
<p>{link(origin_url,'Anthropic’s Claude Conjectures · Genome Gazing #281')} supplied the hypothesis. The error arose in the SAX investigation’s assessment of it.</p>
<p>Claude started a fresh Claude agent with the prompt from the investigation card and restricted it to the HTML pages. A second fresh reader independently flagged the same omission. The investigator and reviewer belonged to the same model family. Independence here refers to forming a judgment before seeing the investigator’s answer.</p>
<h2>Where the reasoning went too far</h2>
<p>Two nearby genetic variants tend to be inherited together. Which one better explains a change in how muscle cells splice the <i>SRL</i> transcript? The investigator favored the frameshift site, rs58255304, over rs9924822.</p>
<p>{link(paths[splicing]+'#C1','Claim C1')} described selected results from GTEx. The broader judgment went beyond that selection. The reviewer formed its own assessment before reading the investigator’s verdict, then checked which results the Argument had used.</p>
<h2>Repeat the check</h2>
<p>The table below collects all 13 skeletal-muscle results for <i>SRL</i> from the {link(paths[signals],'60-row signal table')}. Use the row links to check each result against its source. Five GTEx results assign the frameshift site a probability above 0.93. The other three GTEx results and all five FUSION results put it below 0.25. The Argument cited none of those eight.</p>
<p>The last column gives the posterior inclusion probability (PIP) for rs58255304 under each statistical model. Follow a row number to inspect the underlying study and measurement.</p>
<div class="data" tabindex="0"><table><thead><tr><th>Source</th><th>Cohort</th><th>Measurement</th><th>Lead variant</th><th>Frameshift PIP</th></tr></thead><tbody>{rows}</tbody></table></div>
<h2>What changed</h2>
<p><strong>The attribution remains unresolved.</strong> Several rows use the same participants and different measurements. Counting rows as independent votes would be a second mistake. A stronger argument would explain why particular measurements bear on the proposed mechanism and account for the disagreement across cohorts.</p>
<p>Compare the {link(paths[splicing]+'#verdict','original verdict')} with the {link('sarcalumenin-results.html#known-errors-in-the-published-files','documented correction')}. Both remain visible so you can challenge the review too.</p>
<section><small>What this demonstrates about SAL</small><p>Recording a claim, its supporting citations and the underlying data separately made the omission visible to a reviewer. Whether agents reason more rigorously when they record their work in Artifacts remains untested. Answering that question would require comparing similar investigations with and without SAL.</p></section>
<p>{link('sox5.html','Try reviewing a different argument · SOX5')}</p>""")

# Each stage works even when a fetcher only accepts user-supplied URLs.
def prompt(task, files):
    return task+' Use only these pages. Name inaccessible pages. State that original digests and full papers were not verified on this HTML route.\n'+'\n'.join(home+f for f in files)

def stages(slug):
    short=slug=='sox5'
    first=['AGENT-GUIDE.html',slug+'.html']
    second=[slug+'-review.html']
    if short:
        question='Can Figure 2A–B establish how SOX5 affects DNA repair? Identify the comparison, endpoint, one alternative explanation and what would distinguish it. Use the two passages only.'
        second.extend(paths[n] for n in ('response','assessment','ghosh'))
        audit='Compare the authors’ result with the investigator’s interpretation. Trace both Grounds and decide whether they are independent evidence.'
    else:
        question='Assess Genome Gazing #281 from Anthropic’s Claude Conjectures. Judge frequency, exon use, protein length and abundance, and cardiac effects separately. This is a selected evidence review. Leave unsupported questions open.'
        first+=['sarcalumenin-guide.html']+[paths[n] for n in (
            'claude_pub_conjecture_281_v1','claude_arg_conjecture_281_v1','claude_arg_conjecture_281_cardiac_v1',
            g,signals,'claude_data_assum2022_srl_protein_v1','claude_data_1kg_srl_haplotypes_v1','claude_data_srl_locus_summary_v1')]
        second+=[paths['claude_arg_conjecture_281_assessment_v1']]+[paths[n] for n in sorted(paths) if n.startswith('claude_arg_srl_')]+['pathway.html','sarcalumenin-results.html','independent-review.html']
        audit='Compare your judgments with the original assessment, supporting Arguments, pathway and corrections in that order. Identify any omitted evidence and explain whether it changes the conclusion.'
    return [prompt('Step 1 of 2. Explain SAX and SAL briefly. '+question+' Cite exact evidence, give your independent judgment and STOP. Wait for my comparison prompt. Do not follow links or consult the investigator’s answer.',first),
            prompt('Step 2 of 2. Use your earlier judgment in this chat. If missing, ask for it before opening anything. '+audit+' Cite the specific passages or rows and explain any change in your view.',second)]

index=(out/'index.html').read_text()
for slug in ('sox5','sarcalumenin'):
    one,two=map(e,stages(slug))
    block=''.join(f'<div class="step"><button hidden>Copy {label}</button><details><summary>Show {label}</summary><p class="prompt">{value}</p></details></div>' for label,value in [('1 · Review evidence',one),('2 · Compare answers',two)])
    start,end='<!-- '+slug+' prompts -->','<!-- end '+slug+' -->'
    index=index[:index.index(start)+len(start)]+block+index[index.index(end):]
    for stem in (slug,slug+'-files'):
        file=out/(stem+'.html')
        fallback='<section><h2>Can’t follow links?</h2><p>After your agent gives its judgment, paste the comparison prompt into the same chat.</p><details><summary>Show comparison prompt</summary><p style="white-space:pre-wrap;overflow-wrap:anywhere;user-select:all">'+two+'</p></details></section>'
        file.write_text(file.read_text().replace('</main>',fallback+'</main>'))
(out/'index.html').write_text(index)
locations=[home+str(f.relative_to(out)).removesuffix('index.html') for f in sorted(out.rglob('*.html'))]
(out/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+e(u)+'</loc></url>\n' for u in locations)+'</urlset>\n')
