import json, urllib.request, os, subprocess
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
items=[
 ("refinery_plant_night",4359,"Petrochemical plant at night","https://mixkit.co/free-stock-video/petrochemical-plant-at-night-4359/","refinery"),
 ("industrial_towers_steam",4380,"Towers and steam outlets of an industrial plant","https://mixkit.co/free-stock-video/towers-and-steam-outlets-of-an-industrial-plant-4380/","refinery"),
 ("power_plant_smoke",4362,"Smoke from power plant","https://mixkit.co/free-stock-video/smoke-from-power-plant-4362/","refinery"),
 ("green_bubbly_liquid",3849,"Thick green and bubbly liquid seen in detail","https://mixkit.co/free-stock-video/thick-green-and-bubbly-liquid-seen-in-detail-3849/","green_liquid"),
 ("green_liquid_bubbles",3852,"Green liquid with bubbles, close up","https://mixkit.co/free-stock-video/green-liquid-with-bubbles-close-up-3852/","green_liquid"),
 ("lab_mixing_liquids",4719,"Scientist mixing liquids in a laboratory","https://mixkit.co/free-stock-video/scientist-mixing-liquids-in-a-laboratory-4719/","lab"),
 ("scientist_microscope",4733,"Scientist observing through a microscope","https://mixkit.co/free-stock-video/scientist-observing-through-a-microscope-4733/","lab"),
 ("olive_oil_stream",52473,"A stream of olive oil falling in slow motion over a rustic surface","https://mixkit.co/free-stock-video/a-stream-of-olive-oil-falling-in-slow-motion-over-52473/","oil_pour"),
]
meta={}
for name,i,title,page,subj in items:
    dst=f"src/{name}.mp4"
    ok=False
    for res in ("1080","720","360"):
        u=f"https://assets.mixkit.co/videos/{i}/{i}-{res}.mp4"
        try:
            r=urllib.request.Request(u, headers={"User-Agent":UA})
            with urllib.request.urlopen(r, timeout=120) as resp, open(dst,"wb") as f:
                while True:
                    b=resp.read(1<<20)
                    if not b: break
                    f.write(b)
            ok=True; print("OK",name,res,os.path.getsize(dst)); break
        except Exception as e:
            print("miss",name,res,e)
    if ok:
        meta[name]=dict(file=name,subject=subj,title=title,author="Mixkit contributor (see item page)",license="Mixkit Stock Video Free License",license_url="https://mixkit.co/license/#videoFree",source_page=page,direct_url=u)
json.dump(meta,open("mixkit_meta.json","w"),indent=1)
