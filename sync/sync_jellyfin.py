import json, os, subprocess, tempfile, time
from pathlib import Path
from urllib.parse import urljoin
import requests

BASE=os.environ['JELLYFIN_URL'].rstrip('/')
KEY=os.environ['JELLYFIN_API_KEY']
REPO=os.environ['GITHUB_REPOSITORY']
TOKEN=os.environ['GITHUB_TOKEN']
BRANCH=os.getenv('GITHUB_BRANCH','main')
INTERVAL=int(os.getenv('SYNC_INTERVAL_SECONDS','1800'))
HEAD={'X-Emby-Token':KEY,'Accept':'application/json'}

def sync_once():
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp)/'repo'
        env=os.environ.copy(); env['GIT_ASKPASS']=str(Path(tmp)/'askpass.sh'); env['GIT_TERMINAL_PROMPT']='0'
        Path(env['GIT_ASKPASS']).write_text('#!/bin/sh\necho "$GITHUB_TOKEN"\n'); Path(env['GIT_ASKPASS']).chmod(0o700)
        url=f'https://github.com/{REPO}.git'
        subprocess.run(['git','clone','--depth','1','--branch',BRANCH,url,str(work)],check=True,env=env,stdout=subprocess.DEVNULL)
        out=work/'site'/'data'/'movies.json'; posters=work/'site'/'assets'/'posters'; posters.mkdir(parents=True,exist_ok=True)
        params={'IncludeItemTypes':'Movie','Recursive':'true','Fields':'Overview,Genres,People,ProductionYear,RunTimeTicks,ProviderIds','EnableImages':'false','Limit':10000}
        r=requests.get(f'{BASE}/Items',headers=HEAD,params=params,timeout=60); r.raise_for_status()
        movies=[]
        for item in r.json().get('Items',[]):
            iid=item['Id']; name=item.get('Name','Unbenannter Film'); poster_name=f'{iid}.jpg'; target=posters/poster_name
            try:
                img=requests.get(f'{BASE}/Items/{iid}/Images/Primary',headers=HEAD,params={'maxWidth':600,'quality':85},timeout=30)
                if img.ok and img.content: target.write_bytes(img.content)
            except requests.RequestException: pass
            people=item.get('People',[]); directors=[p.get('Name') for p in people if p.get('Type')=='Director']
            ticks=item.get('RunTimeTicks') or 0
            movies.append({'id':iid,'title':name,'year':item.get('ProductionYear'),'genres':item.get('Genres',[]),'director':', '.join(directors),'runtime':round(ticks/600000000) if ticks else None,'overview':item.get('Overview',''),'poster':f'assets/posters/{poster_name}' if target.exists() else 'assets/img/poster-placeholder.svg'})
        out.write_text(json.dumps(movies,ensure_ascii=False,indent=2),encoding='utf-8')
        subprocess.run(['git','config','user.name','Lichtspielhaus Sync'],cwd=work,check=True);subprocess.run(['git','config','user.email','actions@users.noreply.github.com'],cwd=work,check=True)
        subprocess.run(['git','add','site/data/movies.json','site/assets/posters'],cwd=work,check=True)
        diff=subprocess.run(['git','diff','--cached','--quiet'],cwd=work)
        if diff.returncode==0: print('Keine Änderungen am Filmarchiv.')
        else:
            subprocess.run(['git','commit','-m',f'Filmarchiv synchronisieren ({len(movies)} Filme)'],cwd=work,check=True)
            subprocess.run(['git','push','origin',BRANCH],cwd=work,check=True,env=env)
        print(f'{len(movies)} Filme synchronisiert.')

if __name__=='__main__':
    while True:
        try: sync_once()
        except Exception as e: print(f'Synchronisierung fehlgeschlagen: {e}',flush=True)
        time.sleep(INTERVAL)
