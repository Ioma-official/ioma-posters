# Builds index.html for the IOMA share page.
# Usage: python3 build_page.py posters.json "29 December 2026" index.html
# posters.json: [{"title":"...","time":"12:30","image":"path.png","message":"full WhatsApp caption"}, ...]
import sys,json,base64,io,re,html
from PIL import Image
H=r'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>IOMA posters</title><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<style>*{box-sizing:border-box}body{margin:0 auto;max-width:560px;padding:20px 16px;background:#fff;color:#0d2a6b;font:17px/1.5 system-ui,sans-serif}h1{font-size:28px;margin:0 0 16px}h2{font-size:21px;margin:0}article{margin:0 0 40px}p{margin:4px 0 12px;color:#333}img{width:100%;border:1px solid #ccd;border-radius:8px;margin-top:14px}button{width:100%;min-height:56px;border:0;border-radius:10px;background:#0b6b3a;color:#fff;font:700 18px system-ui,sans-serif}</style></head><body><h1>IOMA posters for WhatsApp</h1><p><b>Posters for __DATE__</b></p><main></main>
<script>
const P=__D__;
for(const p of P){
 const raw=Uint8Array.from(atob(p.b),c=>c.charCodeAt(0)),file=new File([raw],p.n,{type:'image/jpeg'});
 const a=document.createElement('article'),h=document.createElement('h2'),w=document.createElement('p'),b=document.createElement('button'),s=document.createElement('p'),i=new Image();
 h.textContent=p.t;w.textContent=p.w;b.textContent='Share to WhatsApp';i.src=URL.createObjectURL(file);i.alt=p.t;s.setAttribute('role','status');
 b.onclick=async()=>{
  try{navigator.clipboard.writeText(p.m).catch(()=>{})}catch(e){}
  if(!navigator.canShare||!navigator.canShare({files:[file],text:p.m})){s.textContent='This browser cannot share pictures. Open this page in Chrome on your phone.';return}
  try{await navigator.share({files:[file],text:p.m});s.textContent='If the caption was empty, long-press and paste. It is already copied.'}
  catch(e){s.textContent=e.name==='AbortError'?'Sharing was closed.':'Sharing did not open. Try again.'}};
 a.append(h,w,b,s,i);document.querySelector('main').append(a)}
</script></body></html>'''
P=[]
for x in json.load(open(sys.argv[1],encoding='utf-8')):
    assert len(x['message'])<1000,'message too long'
    im=Image.open(x['image']).convert('RGBA');bg=Image.new('RGB',im.size,'white');bg.paste(im,mask=im.split()[3])
    b=io.BytesIO();bg.save(b,'JPEG',quality=88)
    P.append(dict(t=x['title'],w='Suggested time '+x['time'],n='IOMA_'+re.sub(r'[^A-Za-z0-9]+','_',x['title']).strip('_')+'.jpg',m=x['message'],b=base64.b64encode(b.getvalue()).decode()))
assert P,'no posters'
open(sys.argv[3],'w',encoding='utf-8').write(H.replace('__DATE__',html.escape(sys.argv[2])).replace('__D__',json.dumps(P,ensure_ascii=False).replace('</','<\\/')))
print('built',len(P),'posters')
