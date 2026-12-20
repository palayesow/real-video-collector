import re, subprocess, sys
from pathlib import Path
from urllib.parse import urlparse, parse_qs

def normalize(url):
    p=urlparse(url.strip())
    if p.scheme!='https': raise ValueError('HTTPS requis')
    if p.hostname=='youtu.be': ident=p.path.strip('/').split('/')[0]
    elif p.hostname in ('youtube.com','www.youtube.com','m.youtube.com'):
        ident=parse_qs(p.query).get('v',[''])[0] if p.path=='/watch' else (p.path.split('/')[2] if p.path.startswith(('/shorts/','/live/')) else '')
    else: raise ValueError('Lien YouTube requis')
    if not re.fullmatch(r'[A-Za-z0-9_-]{11}',ident): raise ValueError('Identifiant invalide')
    return 'https://www.youtube.com/watch?v='+ident

def collect(url, folder, quality=720, metadata_only=False):
    url=normalize(url)
    if quality not in (480,720,1080): raise ValueError('Qualité invalide')
    args=[sys.executable,'-m','yt_dlp','--ignore-config','--no-playlist','--no-overwrites','--no-progress','--socket-timeout','20','--retries','2','--write-info-json','--write-thumbnail','--write-subs','--write-auto-subs','--sub-langs','en.*,fr.*','--sub-format','vtt','-o',str(Path(folder)/'%(id)s.%(ext)s')]
    if metadata_only: args+=['--skip-download']
    else: args+=['-f',f'bv[height<={quality}][ext=mp4]+ba[ext=m4a]/b[height<={quality}][ext=mp4]','--merge-output-format','mp4','--max-filesize','100M']
    r=subprocess.run(args+['--',url],capture_output=True,text=True,timeout=300)
    return {'url':url,'ok':r.returncode==0,'log':(r.stdout+'\n'+r.stderr)[-6000:]}
