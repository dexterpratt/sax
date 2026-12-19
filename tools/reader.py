"""Build static pages for the two December demonstrations from their pinned catalog.
Run python3 tools/reader.py in sax with sibling clones of both evidence repositories.
Uses read-only git show. No network or packages required. Codex, December 2026.
"""
import json, csv, io, subprocess, hashlib, re
from pathlib import Path
from html import escape as e
from urllib.parse import urljoin,quote
out=Path('docs')
home='https://dexterpratt.github.io/sax/'
cat=json.loads((out/'catalog.json').read_text())
file_hashes={}
def fetch(url,sha=None):
    repo,rev,path=url.removeprefix('https://raw.githubusercontent.com/dexterpratt/').split('/',2)
    assert repo in ('sal-investigations','sax-library') and re.fullmatch('[a-f0-9]{40}',rev)
    b=subprocess.check_output(['git','-C','../'+repo,'show',rev+':'+path])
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
        paths[name]='arguments/'+ident+'/'+name+'.html' if a['type']=='Argument' else url
def link(h,t):return f'<a href="{e(h)}">{e(t)}</a>'
def art(n):return docs[n]['artifact']
def obj(n,k):return next(x for x in docs[n]['objects'] if x['name']==k)
def table(n,p):return list(csv.DictReader(io.StringIO(art(n)[p])))
origin_url='https://conjectures.claude.com/genome-gazing/281'
origin='<p class="origin">Hypothesis from '+link(origin_url,'Anthropic’s Claude Conjectures · Genome Gazing #281')+'. The SAX investigation assesses that proposal separately.</p>'
def page(path,label,title,body):
    if label.startswith('Sarcalumenin') and 'Source extraction' not in label:body=origin+body
    if path in ['pathway.html','arguments/sarcalumenin-conjecture-281/claude_arg_srl_protein_v1.html','arguments/sarcalumenin-conjecture-281/claude_arg_conjecture_281_assessment_v1.html']:
        body='<p>'+link(items['sarcalumenin-conjecture-281']['review_notes'],'Read the corrections to this release')+'</p>'+body
    if path.startswith('arguments/'):
        def local(match):
            href=match[1]
            if href.startswith(('#','https://')):return match[0]
            return 'href="../../'+href+'"'
        body=re.sub('href="([^"]+)"',local,body)
    (out/path).parent.mkdir(exist_ok=True,parents=True)
    prefix='../../' if path.startswith('arguments/') else ''
    (out/path).write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} · SAX</title><link rel="stylesheet" href="{prefix}reader.css"></head><body>
<header><a href="{prefix}./"><b>SAX</b> / Scientific Artifact Exchange</a><nav><a href="{prefix}sox5.html">SOX5</a><a href="{prefix}sarcalumenin.html">Sarcalumenin</a><a href="{prefix}../sal/">SAL ↗</a></nav></header>
<main><small>{e(label)}</small><h1>{e(title)}</h1>{body}</main>
<footer>December 2026 · Agent-built draft awaiting expert review. <a href="https://github.com/dexterpratt/sax/issues">Report a problem</a> · <a href="{prefix}catalog.json">Catalog</a></footer></body></html>''')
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
        return link(dest,'Read supporting argument')+'<p>'+e(text)+'</p>'
    key,_,sel=schema.partition('.')
    assert obj(target,key)['groundable']
    if sel.startswith('quote='):
        text=re.fullmatch(r'quote="(.*)"(?:&nth=\d+)?',sel,re.S)[1]
        assert text in a[prop]
    elif sel.startswith(('row=','col=')):
        opts=dict(s.split('=',1) for s in sel.split('&')); rows=table(target,prop)
        if 'row'in opts:
            rows=[r for r in rows if next(iter(r.values()))==opts['row']]
            assert len(rows)==1
        text='\n'.join(' · '.join(k+' = '+v for k,v in r.items() if 'col' not in opts or k==opts['col']) for r in rows)
        assert text.strip()
    elif sel.startswith('edge='):
        x=next(x for x in cx['edges'] if x['id']==int(sel[5:]))
        text=edge(x)+' · '+x['v']['status'];dest='pathway.html#e'+sel[5:]
    else:text=obj(target,key)['excerpt']
    return '<blockquote>'+e(text)+'</blockquote>'+link(dest,'Inspect original artifact')
count=0
for n,d in docs.items():
    a=art(n)
    if a['type']!='Argument':continue
    sox=n in ('response','assessment')
    label=('SOX5' if sox else 'Sarcalumenin')+' / '+('Source extraction' if 'extracted_from'in a else 'Investigator judgment')
    title=a.get('title',{'response':'Drug response in resistant cells','assessment':'What the assay establishes'}.get(n,n))
    collection=next(k for k in members if n in members[k])
    body='<p>'+link(items[collection]['read']+'#a='+n,'Inspect in the live reader')+' · '+e(', '.join(a['authors']))+' · '+link(urls[n],'Artifact JSON')+'</p>'
    body+='<code>Generated from '+e(n)+'.json · '+urls[n].split('/')[5][:12]+'</code>'
    body+='<p>'+e(a['purpose'])+'</p><section><small>Verdict</small><p>'+e(a['verdict'])+'</p><p>'+e(a['rationale'])+'</p></section>'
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
                body+='<details id="'+t['name']+'"><summary>Evidence · '+t['name']+'</summary><p>'+e(t['rationale'])+'</p>'+resolve(n,t['citation'])+'<code>'+e(t['citation'])+'</code>'
                if t.get('criterion'):body+='<p>Criterion · '+e(t['criterion'])+'</p>'
                body+='</details>'
            elif t['type']=='Claim':body+='<p>'+link('#'+t['name'],'Depends on '+t['name']+' · '+t['statement'])+'</p>'
            else:body+='<p>Assumption · '+e(t['rationale'])+'</p>'
        body+='</article>'
    page(paths[n],label,title,body)
print(count,'displayed grounds')
sox='sox5';srl='sarcalumenin-conjecture-281'
def more(n):return link(urls[n],'Source JSON')
def onward(path,label):return f'<a class="next" href="{path}">{label} →</a>'
def facts(rows):return '<table>'+''.join(f'<tr><th scope="row">{e(k)}</th><td>{e(v)}</td></tr>' for k,v in rows)+'</table>'
def cite(id):
    i=items[id]
    return '<details><summary>Cite this draft</summary><p>Scientific Artifact Exchange, '+e(id)+', 18 December 2026. Agent-generated working draft. Cite the '+link(i['manifest'],'versioned Manifest')+' and the specific Artifact and Ground you used. Cite the original study for its findings.</p><code>'+e(i['manifest'])+'</code></details>'
page('sox5.html','SOX5 / Evidence first','Does a change in drug response explain how DNA repair works?',f"""
<p>Ghosh and colleagues combined a treatment that reduces SOX5 with a PARP inhibitor in two drug-resistant cancer cell lines. Can Figure 2A–B alone establish whether SOX5 acts through homologous recombination, a DNA repair process?</p>
<h2>Read the experiment</h2><article><small>Figure 2A–B · assay</small><blockquote>{e(obj('ghosh','assay')['excerpt'])}</blockquote>
<small>Results · authors’ words</small><blockquote>{e(obj('ghosh','result')['excerpt'])}</blockquote>
{link('https://doi.org/10.1038/s41419-025-07660-7','Original paper')} · {link(obj('ghosh','figure2')['location'],'Figure 2')} · {more('ghosh')}</article>
<p>MTT is a readout of metabolic activity used to estimate cell viability. The authors refer to a supplementary analysis for synergy. That analysis is outside this example. The figure and supplement remain at the journal.</p>
<section><small>Your assessment</small><h3>What did the assay measure directly?</h3>Write down the comparison, one other explanation for the result, and the additional evidence you would need to distinguish them.</section>
{onward('sox5-review.html','Compare judgments')} <p>{link('sox5-files.md','Files for agents')}</p>{cite(sox)}""")
page('sox5-review.html','SOX5 / Compare judgments','One experiment, two questions',f"""
<p>{link('sox5.html','Return to the evidence')}</p>
<h2>What the authors reported</h2><p>{e(art('response')['verdict'])}</p>{link(paths['response'],'Inspect the extraction and its limits')}
<h2>What the investigator inferred</h2><p>{e(art('assessment')['verdict'])}. {e(art('assessment')['rationale'])}</p>
<section><small>Follow a citation</small><p><code>@response.verdict</code>uses the source Argument’s judgment. <code>@ghosh#assay</code>addresses the assay description. Both lead to the same experiment. Counting them as separate replications would overstate support.</p></section>
{onward(paths['assessment'],'Trace both Grounds')}<p>{link('../sal/#GRD-3','Read the SAL citation rule')} · {link('sarcalumenin.html','Try the full investigation')}</p>""")
g='claude_data_gnomad_rs58255304_v1';p='claude_data_assum2022_srl_protein_v1'
row=next(r for r in table(g,'counts') if r['key']=='genome_all')
q=next(r for r in table(p,'summary') if r['analysis']=='pqtl')
page('sarcalumenin.html','Sarcalumenin / Evidence first','Does a common variant shorten a muscle protein?',f"""
<p>The conjecture proposes that people with two copies of a particular version of the <i>SRL</i> gene produce less of the long form of sarcalumenin, and that much of what remains is shorter. Could that also explain a small change in the heart’s electrical activity?</p>
<p>These two checks introduce the investigation. For the complete set of studies, tables and methods, use the {link('sarcalumenin-files.md','evidence index')}.</p>
<h2>How common is this genotype?</h2><article><small>gnomAD v4 · rs58255304 · genomes</small>
{facts([('Total allele count',row['an']),('Deletion copies (T)',row['ac']),('People with two deletions',row['hom_alt'])])}
<p>The reference allele (TC) is the frameshifted one. Assuming each person counted here has two called alleles at this site, how many people have two reference copies?</p>
<details><summary>Check the calculation</summary><p>151,968 ÷ 2 gives 75,984 people. Of these, 24,102 have two deletion copies. Another 82,788 − (2 × 24,102) = 34,584 have one. That leaves 75,984 − 24,102 − 34,584 = 17,298 with two reference copies, or 22.8% of the sample.</p></details>{more(g)}</article>
<h2>Which protein was measured?</h2><article><small>Human right atrial tissue · protein abundance</small>
{facts([('Tests for SRL',q['tests_for_srl']),('Tests in the selected window',q['tests_in_window']),('Frameshift or marker tested',q['frameshift_or_marker_tested']),('Minimum false discovery rate',q['min_fdr'])])}
<p>This dataset measures total sarcalumenin across forms. The conjecture concerns the long form. Which changes could a total measurement miss?</p>{more(p)}</article>
<section><small>Your assessment</small><p>Judge the frequency, protein and cardiac claims separately. For a full review, inspect the {link('sarcalumenin-files.md','data, methods and literature')} before opening the investigator’s findings.</p></section>
{onward('pathway.html','Compare with the pathway model')}<p>{link(paths['claude_arg_conjecture_281_assessment_v1'],'Read the assessment')} · {link(items[srl]['review_notes'].split('#')[0],'Detailed results')}</p>{cite(srl)}""")
body='<p>'+link(items[srl]['read']+'#a='+model,'Open the interactive pathway diagram')+' · '+link('sarcalumenin.html','Return to evidence')+' · '+link(paths['claude_arg_conjecture_281_assessment_v1'],'Full assessment')+' · '+more(model)+'</p><p>Each relationship below carries the investigator’s confidence and qualifications. Follow the supporting argument to inspect the evidence behind that step.</p>'
for x in cx['edges']:
    v=x['v']
    body+=f'<article id="e{x["id"]}"><small>Edge {x["id"]} · {e(v["status"])}</small><h3>{e(edge(x))}</h3><p>{e(v.get("note",""))}</p>'+link(paths[v['justified_by'][1:]],'Why this relationship?')+'</article>'
page('pathway.html','Sarcalumenin / Compare judgments','From genetic variation to cardiac traits',body)
for case,slug in [(sox,'sox5'),(srl,'sarcalumenin')]:
    i=items[case]
    sources=[x['id'] for x in cat['sources'] if (x['id']=='pmid-40274769')==(case==sox)]
    i.update(evidence=home+slug+'.html',files=home+slug+'-files.md',review=home+('sox5-review.html' if case==sox else 'pathway.html'),source_ids=sources)
    lines=['# '+slug.upper()+' · evidence index','',f'[Read the question]({i["evidence"]}) · [Case guide]({i["guide"]}) · [Investigation Manifest]({i["manifest"]})','',
           'Start with the question and source material. Keep the original authors’ interpretation distinct from your own. Record what each observation measures and what it cannot establish. Do not open the investigator review until you have recorded your judgment.']
    if case==srl:lines[1:1]=['',f'Hypothesis from [Anthropic’s Claude Conjectures · Genome Gazing #281]({origin_url}). The SAX investigation is a separate assessment.']
    if case==sox:lines+=['','Use only the two passages on the question page for the first judgment. The publication JSON includes the abstract and the source Argument includes the authors’ conclusion. Open them afterwards to check your reading.']
    if case==srl:lines+=['','Read the case guide first. Start with the count and signal tables. The locus summary is derived. Consult the full credible sets only to check details. Defer the protein survey and target description to the audit because they contain investigator interpretations.']
    delayed=[]
    for key in sources+[case]:
        group=members[key]
        if key==case and case==sox:continue
        lines+=['','## '+key,'',f'[Manifest]({items[key]["manifest"]})','']
        for kind in ('ScientificPublication','Argument','Data','Analysis'):
            for n in group:
                a=art(n)
                if a['type']!=kind or (kind=='Argument' and key==case):continue
                what='Derived data' if a.get('produced_by') else 'Source interpretation' if kind=='Argument' else kind
                title=a.get('title',n).replace('[','(').replace(']',')')
                destination=delayed if n in ('claude_data_survey_srl_protein_v1','claude_data_ot_target_srl_v1') else lines
                destination.append(f'- {what} · [{title}]({urls[n]})')
    lines+=['','## After recording your own judgment','',f'[Compare judgments]({i["review"]})','']
    lines+=delayed
    if case==srl:lines+=['',f'[Known errors and updated results]({i["review_notes"]})','']
    for n in members[case]:
        if art(n)['type'] in ('Argument','Model'):lines.append(f'- [{art(n).get("title",n)}]({urls[n]})')
    (out/(slug+'-files.md')).write_text('\n'.join(lines)+'\n')
(out/'catalog.json').write_text(json.dumps(cat,indent=2)+'\n')
