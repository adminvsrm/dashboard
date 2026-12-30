"""Build the public dashboard. No third-party dependencies."""
import json, csv, re, os, sys, html
from pathlib import Path
from urllib.request import Request, urlopen
os.chdir(Path(__file__).resolve().parent)
G=['Tiếng Việt và CVNSS','Mô hình ngôn ngữ','Trợ lý và tác nhân AI','GIS và dữ liệu không gian','IoT và phần cứng','Nghiên cứu và học liệu','Dữ liệu và tài liệu','Hình ảnh và âm thanh','Chuỗi khối và tài chính','An toàn thông tin','Phát triển phần mềm','Hồ sơ và cộng đồng']
E=['Vietnamese & CVNSS','Language models','AI agents','GIS & spatial data','IoT & hardware','Research & learning','Data & documents','Image & audio','Blockchain & finance','Security','Development','Profiles & community']
Z=['越南语与 CVNSS','语言模型','人工智能助手','地理空间数据','物联网与硬件','研究与学习','数据与文档','图像与音频','区块链与金融','信息安全','软件开发','个人主页与社区']
T=['OSINT','Red Team','PoC/Pentest']
rules=['osint|geoint|open.source.intelligence','red[-_ ]?team|adversary.emulation','pentest|penetration.test|security.test|(?:^|[^a-z])poc(?:$|[^a-z])']
sets=[{'city2graph','jsoncrack','trichdan','web3isgoinggreat','GISData','open_deep_research'}, {'adminvsrm','Root-Cause-Analysis','ubernetes-pentesting','Smart-Contract-Security'}, {'Smart-Contract-Security','Solidity-Security-Testing','On-chain-test-DeFi-using-Foundry','adminvsrm'}]
def tags(r):
    s=r['name']+' '+' '.join(r.get('topics',[]))
    return r.get('tags',[t for t,p,items in zip(T,rules,sets) if r['name'] in items or re.search(p,s,re.I)])
def group(x):
    if tags(x):return G[9]
    s=(x['name']+' '+' '.join(x['topics'])).lower()
    for i,p in enumerate(['cvnss|vietnamese|viet-ime','llm|gpt|llama','agent|chatbot','gis|geodata|geojson|qgis','iot|arduino|esp32','paper|ebook|research','data|pdf|json','voice|image|tts','defi|crypto|chain|solidity','security|auth|cyber']):
        if re.search(p,s):return G[i]
    return G[10]
def api(path):
    h={'Accept':'application/vnd.github+json','User-Agent':'adminvsrm-dashboard'}
    if os.getenv('GH_TOKEN'):h['Authorization']='Bearer '+os.environ['GH_TOKEN']
    with urlopen(Request('https://api.github.com/'+path,headers=h),timeout=30) as f:return json.load(f)
def refresh(rows):
    old={r['id']:r for r in rows if 'id' in r}
    out=[]
    page=1
    while True:
        batch=api(f'users/adminvsrm/repos?type=owner&sort=full_name&direction=asc&per_page=100&page={page}')
        for x in batch:
            if x['private'] or x['visibility']!='public' or x['owner']['login'].lower()!='adminvsrm':continue
            name=x['name']
            r=old.get(x['id'],{}).copy()
            r.update(name=name,id=x['id'],topics=sorted(x.get('topics',[])),language=x['language'],stars=x['stargazers_count'],archived=x['archived'])
            r.setdefault('group',group(r))
            r.setdefault('description','')
            if not r['description'] or not r.get('en') or not r.get('zh'):r['original']=x.get('description') or ''
            if not x['fork']:r['parent']=None
            elif not r.get('parent') or old.get(x['id'],{}).get('name')!=name:
                detail=api('repos/adminvsrm/'+name)
                p=detail['parent']
                if p['private'] or p['visibility']!='public':raise ValueError('Parent not public')
                r['parent']=p['full_name']
            out.append(r)
        if len(batch)<100:break
        page+=1
    if len(out)!=api('users/adminvsrm')['public_repos'] or len(set(r['id'] for r in out))!=len(out) or not out:raise ValueError('Incomplete public inventory')
    return sorted(out,key=lambda x:x['name'].lower())
def esc(s):
    return html.escape(' '.join(s.split())).replace('|','&#124;').replace('[','&#91;').replace(']','&#93;').replace('!','&#33;').replace(chr(96),'&#96;')
def field(v):
    s=str(v or '') if v!=0 else '0'
    return "'"+s if s.lstrip().startswith(('=','+','-','@')) else s
def pack(v):return json.dumps(v,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
def build(rows):
    base='https://github.com/adminvsrm/'
    f=sum(bool(x['parent']) for x in rows)
    n=len(rows)
    for r in rows:
        assert re.fullmatch('[a-zA-Z0-9_.-]+',r['name']) and r['group'] in G
        if r['parent']:assert re.fullmatch('[a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+',r['parent'])
    Path('catalog.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    with open('danh-muc.csv','w',encoding='utf-8-sig',newline='') as dest:
        w=csv.writer(dest,quoting=csv.QUOTE_ALL)
        w.writerow(['Tên kho','Nhóm','Tóm tắt','Địa chỉ','Nguồn','Kho cha','Ngôn ngữ chính','Số sao','English','简体中文','Chuyên đề'])
        for r in rows:
            w.writerow(map(field,[r['name'],r['group'],r['description'] or r.get('original'),base+r['name'],'Fork' if r['parent'] else 'Độc lập','https://github.com/'+r['parent'] if r['parent'] else '',r['language'],r['stars'],r.get('en'),r.get('zh'),', '.join(tags(r))]))
    app=Path('template.html').read_text(encoding='utf8').replace('__COVER__',Path('cover.svg').read_text(encoding='utf8')).replace('__GROUPS__',pack([G,E,Z])).replace('__ROWS__',pack([dict(r,tags=tags(r)) for r in rows]))
    Path('index.html').write_text(app,encoding='utf8')
    md=['<img src="cover.svg" width="100%" alt="adminvsrm / OSINT · Red Team · PoC/Pentest">','',f'**{n} kho công khai**　·　{n-f} độc lập　·　{f} bản fork　·　12 nhóm　·　3 chuyên đề','',
    '[**Tải dashboard · Download · 下载**](https://github.com/adminvsrm/dashboard/raw/refs/heads/main/index.html)　 /　[CSV](danh-muc.csv)　 /　[JSON](catalog.json)　 /　[Đồng bộ](.github/workflows/sync.yml)　 /　[Quản trị](QUAN-TRI.md)','',
    'Mở tệp HTML và chọn ngôn ngữ. · Open the HTML file and select English. · 打开 HTML 文件并选择简体中文。','',
    '## OSINT　 /　 Red Team　 /　 PoC/Pentest','','Các chuyên đề có thể trùng nhau. Mỗi kho chỉ được tính một lần trong tổng số.','','|Chuyên đề · Focus · 专题|Kho · Repositories · 仓库|','|:--|:--|']
    for t in T:
        sub=[r for r in rows if t in tags(r)]
        md.append(f'|**{t}** ({len(sub)})|'+' · '.join('['+r['name']+']('+base+r['name']+')' for r in sub)+'|')
    md+=['','## Tổng quan','','|Chủ đề · Topic · 主题|Tổng|Độc lập|Fork|','|:--|--:|--:|--:|']
    detail=[]
    for i,g in enumerate(G):
        sub=[r for r in rows if r['group']==g]
        c=sum(bool(r['parent']) for r in sub)
        md.append(f'|[{g} · {E[i]} · {Z[i]}](#nhom-{i})|{len(sub)}|{len(sub)-c}|{c}|')
        detail+=['',f'<a name="nhom-{i}"></a>','',f'## {g} · {E[i]} · {Z[i]}','','[↑ Tổng quan](#tổng-quan)','','|Kho · Repo · 仓库|Việt · English · 简体中文|Nguồn · Source · 来源|','|:--|:--|:--|']
        for r in sub:
            a=r['name']
            p=r['parent']
            link=f'[{p}](https://github.com/{p})' if p else '—'
            desc='<br>'.join(esc(x) for x in [r['description'],r.get('en'),r.get('zh'),r.get('original')] if x) or '—'
            detail.append(f'|[{a}]({base}{a})|{desc}|{link}|')
    md+= [f'|**Σ**|**{n}**|**{n-f}**|**{f}**|','','Độc lập chỉ trạng thái không phải fork trên GitHub. Các bài thực hành bảo mật dành cho môi trường được cấp phép.']+detail
    Path('README.md').write_text('\n'.join(md)+'\n',encoding='utf8')
if __name__=='__main__':
    data=json.loads(Path('catalog.json').read_text(encoding='utf8'))
    build(refresh(data) if '--refresh' in sys.argv else data)
