import streamlit as st
from pathlib import Path
import tempfile, zipfile, io, json, os, hmac
from collector import normalize, collect
st.set_page_config(page_title='REAL Video Collector',page_icon='🎬')
st.title('REAL Video Collector V1')
password=os.getenv('COLLECTOR_PASSWORD','')
if not password:
    try: password=st.secrets.get('COLLECTOR_PASSWORD','')
    except Exception: pass
if not password:
    st.info('Configurez COLLECTOR_PASSWORD dans les secrets Streamlit.')
    st.stop()
if not hmac.compare_digest(st.text_input('Mot de passe',type='password').encode(),password.encode()): st.stop()
project=st.text_input('Projet','Le voyage de ta valise')
links=st.text_area('Liens YouTube (un par ligne)',height=180)
quality=st.selectbox('Qualité maximale',[480,720,1080],index=1)
metadata=st.checkbox('Métadonnées uniquement',value=True)
allowed=st.checkbox('Je dispose des autorisations nécessaires pour les fichiers collectés')
if st.button('Lancer la collecte',disabled=not (allowed or metadata)):
    st.session_state.pop('archive',None)
    urls=[]
    for line in links.splitlines():
        if not line.strip(): continue
        try:
            u=normalize(line)
            if u not in urls: urls.append(u)
        except ValueError as e: st.warning(str(e))
    if not urls or len(urls)>20: st.error('Entrez entre 1 et 20 liens valides.'); st.stop()
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp); results=[]; bar=st.progress(0)
        for i,u in enumerate(urls):
            try: result=collect(u,folder,quality,metadata)
            except Exception as e: result={'url':u,'ok':False,'log':str(e)}
            results.append(result); bar.progress((i+1)/len(urls))
            with st.expander(u+' — '+('OK' if result['ok'] else 'Erreur')): st.code(result['log'])
            if sum(p.stat().st_size for p in folder.iterdir() if p.is_file())>200_000_000:
                st.error('Lot trop volumineux. Réduisez le nombre de liens.'); st.stop()
        (folder/'manifest.json').write_text(json.dumps({'project':project,'results':results},ensure_ascii=False,indent=2))
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,'w') as z:
            for p in folder.iterdir():
                if p.is_file() and not p.name.endswith(('.part','.ytdl')): z.write(p,p.name)
        st.session_state['archive']=buf.getvalue()
if 'archive' in st.session_state: st.download_button('Récupérer le ZIP',st.session_state['archive'],'REAL_references.zip','application/zip')
