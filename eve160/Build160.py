"""Assemble EVE 160 offline. Run inside the review directory, with EVE 159 beside it."""
from Perform160 import H,Run159,Shelf,TIP,sha,need,enc
from pathlib import Path
import base64,json,zlib,argparse
def build(donor):
    buf=donor.read_bytes()
    need(sha(buf)=='fc11687443ee004a8a967788836b32b6eb3c3207d73eb60b0e80070b39aa12f2','WA7 lab fingerprint')
    doc=buf.decode('utf-8')
    pages=[];segments=[]
    with Run159.inherited() as (v,g),Shelf(v,H/'Garden160',TIP) as bank:
        for (_,x),rd in zip(bank.parts,bank.readers,strict=True):
            segments.append([[a,b,start+len(pages),qty] for a,b,start,qty in x['streams']])
            for j in range(len(rd.desc)):
                raw=rd.page(j)
                pages.append([sha(raw),base64.b64encode(zlib.compress(raw,6)).decode('ascii')])
        need(len(pages)==512 and sum(bank.head['totals'])==1099220,'wrong edition')
    def text(name):return (H/name).read_text(encoding='utf-8')
    def js(v):return enc(v).decode('ascii').replace('<',r'\u003c')
    script='\n'.join(['const SP='+js(json.loads(text('Sphere160.json')))+';',
                      'const CAT='+js(dict(tip=TIP,segments=segments,pages=pages))+';',
                      text('Score160.js'),text('View160.js')])
    csp="default-src 'none'; script-src 'unsafe-inline' 'wasm-unsafe-eval'; style-src 'unsafe-inline'; img-src blob: data:; base-uri 'none'; form-action 'none'"
    doc=doc.replace('<head>','<head>\n<meta http-equiv="Content-Security-Policy" content="'+csp+'">',1)
    doc=doc.replace('AuraOS · The Mathematical Garden · Autonomous L0–L4 Self-Promoting Lab','EVE 160 · The Mathematical Garden')
    doc=doc.replace('AuraOS · The Mathematical Garden · Autonomous L0–L4','Live Garden · Autonomous L0–L4')
    doc=doc.replace('ISOLATED FROM LIVE LAB &amp; WA5','NEW LOCAL BRANCH · NO AGENT CONTROL')
    doc=doc.replace('garden_p${garden.pulses}_l4','garden_p${cart.metadata.pulses}_l4').replace('${garden.laws.size.toLocaleString()} unified laws','${cart.metadata.total_unified_laws.toLocaleString()} unified laws')
    # Escape donor receipt text before interpolation into the clickable discovery feed.
    for expr in ['item.name','item.canonical','item.pulse','item.cls','item.wasmBytes || 0','safeStr','item.period','(garden.familyCounts[k] || 0).toLocaleString()','st']:
        doc=doc.replace('${'+expr+'}','${html160('+expr+')}')
    esc="""function html160(v){return String(v).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'","&#39;")}"""
    anchor='\nrefreshUI();\nrequestAnimationFrame(tickFrame);'
    need(doc.count(anchor)==1 and doc.count('<body>')==1 and '</script>' not in script,'module placement')
    doc=doc.replace('<body>','<body>\n'+text('Studio160.html'),1)
    doc=doc.replace(anchor,'\n'+esc+'\n'+script+'\n'+anchor,1)
    return doc.encode('utf-8')
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--donor',type=Path)
    a.add_argument('--output',type=Path,default=H/'GardenTriMeta160.html')
    args=a.parse_args()
    src=args.donor or next(p/'AuraOS_Mathematical_Garden_Autonomous_L4.html' for p in
        (Path.home()/'AuraOS-Workspaces'/'Gemini_Work_Agent_7_2026-12-30',H.parent/'src'/'EVE160')
        if (p/'AuraOS_Mathematical_Garden_Autonomous_L4.html').is_file())
    out=build(src)
    if args.output.exists():need(args.output.read_bytes()==out,'keep existing work, choose another --output')
    else:
        with args.output.open('xb') as f:f.write(out)
    print(args.output.name,len(out),sha(out))
