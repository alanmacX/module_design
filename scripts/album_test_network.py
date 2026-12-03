"""Optional local response fixtures for browser CI without CDN access."""
from pathlib import Path
import os
import re

def install(page):
    cache=os.environ.get('ALBUM_ART_FIXTURES')
    if not cache:
        return
    src=Path(__file__).resolve().parents[1]/'catalog-v2/album/sleeve.js'
    art={url:Path(cache)/name for name,url in re.findall(r"'([^']+\.jpg)':'(https://is1-ssl\.[^']+)'",src.read_text())}
    assert len(art)==4 and all(p.is_file() for p in art.values())
    for url,path in art.items():
        page.route(url,lambda route,_request,p=path:route.fulfill(path=p,content_type='image/jpeg',headers={'Access-Control-Allow-Origin':'*'}))
