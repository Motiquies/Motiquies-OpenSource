"""Export the same Windows help lesson, incl. quiz and local illustrations, as one offline document."""
from pathlib import Path
import os,re,base64,mimetypes
from collections import Counter
from atlas_viewer import DELIVERY,PREVIOUS,brand
WEB=Path(os.environ['WEB'])
OUT_NAME='01A-软件下载辨认与卸载练习.html'

def compact_link(m):
    loc=m.group(1)
    f=(WEB/loc).resolve(strict=True)
    assert f.is_relative_to(WEB.resolve()) and f.suffix.lower() in ('.png','.webp','.jpg','.svg')
    typ={'.png':'png','.webp':'webp','.jpg':'jpeg','.svg':'svg+xml'}[f.suffix.lower()]
    prefix = 'data:image/' + typ + ';base64'
    url = ','.join([prefix, base64.b64encode(f.read_bytes()).decode('ascii')])
    return 'src="' + url + '"'

def read(which):
    return (WEB/which).read_text('utf8')

def publish():
    page=read('server-help.html')
    doc=page.split('id="windows-cleanup-template"')[1].split('>',1)[1].split('</template>')[0]
    doc=doc.replace('server-help.html?article=windows-cleanup#','#')
    doc=re.sub(r'href="((?:server-help\.html|help/)[^"]*)"', r'href="https://motiquies.yuchan.moe/\1"',doc)
    doc=re.sub(r'href="assets/help/windows-lab/[^"]+"',r'href="#zoom" aria-haspopup="dialog"',doc)
    doc=re.sub(r'src="(assets/[^"]+)"',compact_link,doc)
    doc=doc.replace('loading="lazy"','loading="eager"')
    doc=re.sub(r'<a (?![^>]*rel=)(?=href="https://)',r'<a rel="noopener noreferrer" ',doc)
    assert not re.search(r'(href|src)="assets/',doc)
    ids=Counter(re.findall(r'\bid="([^"]+)"',doc))
    assert max(ids.values())==1 and not (set(re.findall(r'href="#([^"]*)"',doc))-set(ids)-{'zoom'})
    assert doc.count('data-os-quiz')==6 and doc.count('data:application/zip;')==1
    style=Path(__file__).with_name('atlas_handout.css.txt').read_text('utf8')+'\n'+read('assets/pages/windows-cleanup.css')+'\n'+read('assets/pages/origin-lab.css')+'\n'+read('assets/pages/popup-locator.css')
    code=read('assets/help/tool-picker.js')+'\n'+read('assets/help/origin-lab.js')+'\n'+read('assets/help/popup-locator.js')
    assert 'url(' not in style and 'fetch(' not in code and '</script' not in code
    mark=brand(PREVIOUS/'画面索引')[0]
    template='''<!DOCTYPE html>
<html lang="zh-CN" data-site-lang="zh"><head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="format-detection" content="telephone=no"><meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; script-src 'unsafe-inline'; style-src 'unsafe-inline'; object-src 'none'; base-uri 'none'; form-action 'none'; connect-src 'none'">
<link rel="icon" href="data:,">
<title>01A · 清理弹窗，选对软件 | Motiquies</title>
<script>
const english=new URL(location.href).searchParams.get("lang")==="en";
if(english){document.documentElement.lang="en";document.documentElement.dataset.siteLang="en";document.title="01A · Remove clutter and choose tools | Motiquies"}
</script><style>__STYLE__</style></head>
<body class="article-page help-article-page">
<header class="book-top" id="top">
 <span class="mark-frame"><img alt="Motiquies" src="__MARK__"></span>
 <small><span class="text-zh">01A　离线练习</span><span class="text-en" lang="en">01A　Offline practice</span></small>
 <a href="?lang=en" class="text-zh" lang="en">English</a><a href="?lang=zh" class="text-en" lang="zh">中文</a>
</header>
<main class="article-main">__DOC__</main>
<footer class="book-footer">
<span><span class="text-zh">图片和练习已放在本页。只有打开项目网站、调查报告和其他帮助页时才需要联网。</span><span class="text-en" lang="en">Images and practice exercises are included. Only project sites, reports and other guides require an internet connection.</span></span>
<a href="#top"><span class="text-zh">回到页首 ↑</span><span class="text-en" lang="en">Top ↑</span></a>
</footer>
<dialog id="zoom" aria-label="实拍 / Image"><button type="button"><span class="text-zh">关闭大图</span><span class="text-en" lang="en">Close image</span></button><img alt=""></dialog>
<script>
__CODE__
;(()=>{
 const zoom=document.getElementById("zoom"),image=zoom.querySelector("img");
 const back=zoom.querySelector("button");
 for (const a of document.querySelectorAll(".lab-photo")){
   a.addEventListener("click",e=>{
     e.preventDefault();const source=a.querySelector("img");
     image.src=source.src;image.alt=source.alt;
     if (zoom.showModal)zoom.showModal();else zoom.setAttribute("open","");
     back.focus({preventScroll:true});
   });
 }
 back.onclick=()=>{if(zoom.close)zoom.close();else zoom.removeAttribute("open")};
 zoom.onclick=e=>{if(e.target===zoom)back.click()};
 for(const a of document.querySelectorAll("a[href^='https://']")){
   a.target="_blank";a.rel="noopener noreferrer";
 }
 for(const a of document.querySelectorAll(".book-top a")){
   a.addEventListener("click",()=>{a.hash=location.hash});
 }
 let closed=[];
 addEventListener("beforeprint",()=>{closed=Array.from(document.querySelectorAll("details:not([open])"));for(const d of closed)d.open=true});
 addEventListener("afterprint",()=>{for(const d of closed)d.open=false});
})();
</script></body></html>'''
    full=template.replace('__STYLE__',style).replace('__MARK__',mark).replace('__DOC__',doc).replace('__CODE__',code)
    file=DELIVERY/OUT_NAME
    file.parent.mkdir(exist_ok=True,parents=True)
    file.write_text(full,'utf8',newline='\n')
    print(file, file.stat().st_size,len(ids),'anchors',doc.count('data-os-terms='),'cases')
if __name__=='__main__':publish()
