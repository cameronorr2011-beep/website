import json, urllib.request, urllib.parse, os, subprocess, sys
UA="OrrBioVideoBot/1.0 (cameronorr2011@gmail.com)"
API="https://commons.wikimedia.org/w/api.php"
def api(params):
    params=dict(params); params["format"]="json"
    u=API+"?"+urllib.parse.urlencode(params)
    r=urllib.request.Request(u, headers={"User-Agent":UA})
    return json.load(urllib.request.urlopen(r, timeout=30))
commons=[
 ("oooze_bioreactor","File:DIY Algae bioreactor - for art installation 'ooze'.webm","bioreactor"),
 ("spirulina_farm","File:VIDEOPHONIC - La Ferme à Spiruline, au CCO.webm","algae_farm"),
 ("photosynthese_algen","File:Photosynthese der Algen.webm","algae_lab"),
 ("colonial_algae_klepnev","File:Колониальная водоросль.webm","micro_algae_colonial"),
 ("algae_klepnev","File:Водоросль.webm","micro_algae"),
 ("desmid_klepnev","File:Десмдиевая водоросль.webm","micro_algae"),
 ("closterium_parvulum","File:Closterium parvulum.webm","micro_algae"),
 ("oscillatoria_gleocapsa","File:Video- The Cyanobacteria- Oscillatoria and Gleocapsa.webm","micro_algae_cc0"),
 ("volvox_klepnev3","File:Вольвокс 3.webm","micro_algae_colonial"),
 ("rotifer_on_alga","File:Rotifer on alga DSC 6953.webm","micro_algae"),
 ("two_green_ciliates","File:Two green ciliates DSC 1535.webm","micro_algae"),
 ("ephemeral_pond","File:Water of an Ephemeral Pond.webm","pond_water"),
 ("pond_water_100x","File:Pond water at 100x magnification.webm","micro_pond_water"),
 ("oscillatoria_motion","File:Filamentous Cyanobacterium Oscillatoria in motion.webm","micro_algae"),
]
def get(u, out):
    r=urllib.request.Request(u, headers={"User-Agent":UA})
    with urllib.request.urlopen(r, timeout=180) as resp, open(out,"wb") as f:
        while True:
            b=resp.read(1<<20)
            if not b: break
            f.write(b)
meta={}
for name,title,subj in commons:
    d=api({"action":"query","titles":title,"prop":"imageinfo","iiprop":"url|size|mime|extmetadata"})
    p=list(d["query"]["pages"].values())[0]
    ii=p["imageinfo"][0]; em=ii.get("extmetadata",{})
    import re
    def g(k):
        return re.sub(r"<[^>]+>","",str(em.get(k,{}).get("value",""))).strip()
    url=ii["url"].split("?")[0]
    ext=os.path.splitext(url)[1].lower()
    dst=f"src/{name}{ext}"
    if not os.path.exists(dst) or os.path.getsize(dst)<1000:
        try:
            get(url,dst); print("OK",name,os.path.getsize(dst))
        except Exception as e:
            print("FAIL",name,e); continue
    meta[name]=dict(file=name,subject=subj,title=title.replace("File:",""),author=g("Artist"),license=g("LicenseShortName"),license_url=g("LicenseUrl"),source_page="https://commons.wikimedia.org/wiki/"+urllib.parse.quote(title.replace(" ","_")),direct_url=url,width=ii.get("width"),height=ii.get("height"),description=g("ImageDescription")[:300])
json.dump(meta,open("commons_meta.json","w"),indent=1,ensure_ascii=False)
print("meta saved", len(meta))
