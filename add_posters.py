# Adds posters to the IOMA share page (posters.json + posters/). index.html is never rebuilt.
# Usage, from the repository folder: python3 add_posters.py /path/new.json 2026-12-29
# new.json: [{"title":"Scholarship in Portugal","kind":"scholarship" or "guide","country":"Portugal" (optional),
#   "deadline":"2027-01-07" (scholarships only),"time":"12:30","image":"/path/picture.png","message":"full WhatsApp caption"}, ...]
# Running it twice with the same title and date replaces that poster, it does not add a second one.
import sys,json,os,re,hashlib,datetime
from PIL import Image
KEEP_DAYS=90
src,day=sys.argv[1],sys.argv[2]
d=datetime.date.fromisoformat(day)
new=json.load(open(src,encoding='utf-8'))
assert new,'no posters'
os.makedirs('posters',exist_ok=True)
old=json.load(open('posters.json',encoding='utf-8'))['posters'] if os.path.exists('posters.json') else []
for x in new:
    assert x['title'].strip() and x['message'].strip(),'title or message missing'
    assert len(x['message'])<1000,'message too long'
    assert x['kind'] in('scholarship','guide'),'kind must be scholarship or guide'
    assert re.fullmatch(r'\d\d:\d\d',x['time']),'time must look like 12:30'
    if x.get('deadline'): datetime.date.fromisoformat(x['deadline'])
    same=[p for p in old if p['date']==day and p['title']==x['title']]
    if same: pid=same[0]['id']; old=[p for p in old if p['id']!=pid]
    else: pid=f"{day}-{max([int(p['id'].rsplit('-',1)[1]) for p in old if p['date']==day],default=0)+1}"
    im=Image.open(x['image']).convert('RGBA');bg=Image.new('RGB',im.size,'white');bg.paste(im,mask=im.split()[3])
    path=f'posters/{pid}.jpg';bg.save(path,'JPEG',quality=88,optimize=True,progressive=True)
    old.append(dict(id=pid,date=day,title=x['title'].strip(),kind=x['kind'],country=x.get('country',''),deadline=x.get('deadline',''),
        time=x['time'],image=path,v=hashlib.sha1(open(path,'rb').read()).hexdigest()[:8],w=im.width,h=im.height,message=x['message']))
    print('added',pid,x['title'])
cut=(d-datetime.timedelta(days=KEEP_DAYS)).isoformat()
for p in old:
    if p['date']<cut and os.path.exists(p['image']): os.remove(p['image'])
old=[p for p in old if p['date']>=cut]
old.sort(key=lambda p:int(p['id'].rsplit('-',1)[1]));old.sort(key=lambda p:p['date'],reverse=True)
json.dump({'posters':old},open('posters.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('page now has',len(old),'posters')
