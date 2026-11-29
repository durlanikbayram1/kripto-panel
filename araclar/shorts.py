"""Kripto Bot Shorts üretici (kanal tarzı: siyah terminal, amber başlık, DEMO rozeti, kelime vurgulu altyazı).
Kullanım: python3 shorts.py bolum.json cikis.mp4
Ses: piper tr_TR-dfki-medium (kanalın sesi). Model yoksa huggingface'den indirilir.
bolum.json:
{"baslik":"HER HATAYI KAYDEDİYORUM","seri":[5,5] (opsiyonel: bölüm no, toplam),
 "sonraki":"Gün sonu sonuçları", "adimlar":[{"t":"Bu işlem [r]zararla[/r] kapandı.","ses":"(opsiyonel okunuş)","panel":{...}} ...]}
Altyazı vurgusu: [a]amber[/a] [g]yeşil[/g] [r]kırmızı[/r]. Panel bir önceki adımdan devam eder (yeni panel verilmezse).
Panel türleri: kanca{s1,s2} · demo{} · buyuk{deger,alt,renk} · tablo{ust,alt_ust,satirlar:[[coin,saat,yuzde,tl,sonuc,renk]],toplam,toplam_renk}
 · cubuk{ust,alt_ust,satirlar:[[ad,deger,etiket,renk]]} · cizgi{ust,seri:[...],isaretler:[[i,metin,renk]],yatay:[[deger,metin,renk]],alt_etiket,alt_renk}
 · kartlar{ust,kartlar:[{ad,alt,deger,renk,seri,vurgu}]} · maddeler{ust,maddeler:[[metin,renk]]} · son{}"""
import json,sys,os,re,subprocess,wave,random,math,urllib.request
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1080,1920,30
BG=(8,9,11);AMB=(255,197,61);TX=(236,234,228);DIM=(120,124,132);GRN=(52,211,140);RED=(255,82,82);LN=(36,40,47);PNL=(14,16,19)
R={"a":AMB,"g":GRN,"r":RED,"t":TX,"d":DIM}
FD="/usr/share/fonts/truetype/dejavu/"
def F(s,mono=False,b=True): return ImageFont.truetype(FD+("DejaVuSansMono" if mono else "DejaVuSans")+("-Bold" if b else "")+".ttf",s)
MODEL=os.environ.get("PIPER_MODEL",os.path.expanduser("~/piper/tr_TR-dfki-medium.onnx"))
def model_hazirla():
    if os.path.exists(MODEL): return
    os.makedirs(os.path.dirname(MODEL),exist_ok=True)
    for e in ("",".json"):
        urllib.request.urlretrieve("https://huggingface.co/rhasspy/piper-voices/resolve/main/tr/tr_TR/dfki/medium/tr_TR-dfki-medium.onnx"+e,MODEL+e)
def arka(seed):
    rnd=random.Random(seed); im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    for x in range(0,W,90): d.line([(x,0),(x,H)],fill=(13,14,17))
    for y in range(0,H,90): d.line([(0,y),(W,y)],fill=(13,14,17))
    f=F(26,True,False)
    for _ in range(26):
        t=rnd.choice(["BTC","ETH","SOL","XRP","AVAX","+2,94","-1,35","+0,65","-0,41","0,70","+1,18","-0,78"])
        d.text((rnd.randint(20,W-120),rnd.randint(170,H-200)),t,font=f,fill=(30,32,37))
    return im
def ust(d,baslik):
    d.text((50,62),baslik,font=F(40),fill=AMB)
    fb=F(30,True); t="DEMO HESAP"; w=d.textlength(t,font=fb)
    x2=W-50; x1=x2-w-80; d.rounded_rectangle([x1,42,x2,110],radius=12,fill=(40,10,12),outline=RED,width=3)
    d.ellipse([x1+20,64,x1+44,88],fill=RED); d.text((x1+56,58),t,font=fb,fill=(255,140,140))
    d.line([(50,160),(W-50,160)],fill=LN,width=2)
    t="DEMO HESAP · SANAL PARA · YATIRIM TAVSİYESİ DEĞİLDİR"; f=F(26,True); d.text(((W-d.textlength(t,font=f))/2,H-80),t,font=f,fill=(110,114,122))
def parcala(t):
    out=[];renk=TX
    for p in re.split(r"(\[/?[agrtd]\])",t):
        if not p: continue
        m=re.fullmatch(r"\[([agrtd])\]",p)
        if m: renk=R[m.group(1)]; continue
        if re.fullmatch(r"\[/[agrtd]\]",p): renk=TX; continue
        out.append((p,renk))
    return out
def altyazi(d,t,y=1450):
    f=F(58); parcalar=parcala(t)
    kel=[]; 
    for s,r in parcalar:
        for i,w in enumerate(re.split(r"(\s+)",s)):
            if w: kel.append((w,r))
    satirlar=[[]];gen=0
    for w,r in kel:
        ww=d.textlength(w,font=f)
        if gen+ww>W-120 and w.strip(): satirlar.append([]);gen=0
        if not satirlar[-1] and not w.strip(): continue
        satirlar[-1].append((w,r));gen+=ww
    y-= (len(satirlar)-1)*38
    for s in satirlar:
        tw=sum(d.textlength(w,font=f) for w,_ in s); x=(W-tw)/2
        for w,r in s: d.text((x,y),w,font=f,fill=r); x+=d.textlength(w,font=f)
        y+=76
def kutu(d,x1,y1,x2,y2,ol=LN,fill=PNL,w=2): d.rounded_rectangle([x1,y1,x2,y2],radius=16,fill=fill,outline=ol,width=w)
def renk(r,vars=TX): return R.get(r,vars) if isinstance(r,str) else (r or vars)
def panel(d,p):
    tur=p.get("tur"); y0=230
    if p.get("ust"): d.text((60,y0),p["ust"],font=F(40,True),fill=AMB); y0+=58
    if p.get("alt_ust"): d.text((60,y0),p["alt_ust"],font=F(24,True,False),fill=DIM); y0+=44
    if tur=="kanca":
        f=F(150); 
        for i,(s,r) in enumerate(((p["s1"],RED),(p.get("s2",""),TX))):
            if s: d.text(((W-d.textlength(s,font=f))/2,380+i*175),s,font=f,fill=r if not p.get("renk"+str(i+1)) else renk(p["renk"+str(i+1)]))
        uz=max(d.textlength(p["s1"],font=f),d.textlength(p.get("s2",""),font=f))
        d.rectangle([(W-uz)/2,750,(W+uz)/2,760],fill=renk(p.get("cizgi","r")))
        fx=F(32,True); x=-60
        for t in p.get("serit",["%-1,35","%+0,46","%-0,41","%0,00","%-1,35","%+0,65"]):
            w=d.textlength(t,font=fx)+60; kutu(d,x,1170,x+w+20,1240,fill=(16,18,21))
            d.text((x+30,1185),t,font=fx,fill=GRN if "+" in t else (TX if "0,00" in t else RED)); x+=w+40
    elif tur=="demo":
        kutu(d,120,330,W-120,880,ol=RED,fill=(14,10,11),w=5)
        for t,f,r,y in (("DEMO HESAP",F(84),RED,390),("SANAL $100",F(70,True),AMB,530),("her strateji için",F(34,True,False),DIM,630),("GERÇEK PARA YOK",F(58),GRN,710)):
            d.text(((W-d.textlength(t,font=f))/2,y),t,font=f,fill=r)
        st=Image.new("RGBA",(420,130),(0,0,0,0)); sd=ImageDraw.Draw(st); sd.rounded_rectangle([5,5,415,125],radius=10,outline=RED,width=6); sd.text((110,22),"TEST",font=F(76),fill=RED)
        st=st.rotate(-12,expand=True,resample=Image.BICUBIC); d._image.paste(st,(560,800),st)
    elif tur=="buyuk":
        f=F(p.get("boy",190)); s=p["deger"]; d.text(((W-d.textlength(s,font=f))/2,y0+150),s,font=f,fill=renk(p.get("renk","a")))
        if p.get("alt"):
            fa=F(40,True,False); d.text(((W-d.textlength(p["alt"],font=fa))/2,y0+400),p["alt"],font=fa,fill=TX)
        if p.get("kutular"):
            n=len(p["kutular"]); x=(W-n*100+20)/2
            for k in p["kutular"]:
                r=renk(k,DIM); kutu(d,x,y0+490,x+80,y0+570,ol=r,fill=r if k!="bos" else PNL)
                d.text((x+24,y0+500),{"r":"✗","g":"✓"}.get(k,"?"),font=F(46),fill=TX if k!="bos" else DIM); x+=100
    elif tur=="tablo":
        kutu(d,40,y0,W-40,y0+80,fill=(20,22,26)); fh=F(26,True)
        for t,x in (("COİN",70),("SAAT",380),("%",520),("TL",690),("SONUÇ",880)): d.text((x,y0+24),t,font=fh,fill=DIM)
        y=y0+100
        for s in p["satirlar"]:
            r=renk(s[5] if len(s)>5 else "r"); kutu(d,40,y,W-40,y+110,ol=r if r!=TX else LN,fill=(30,12,14) if r==RED else ((10,26,20) if r==GRN else PNL),w=3)
            d.text((70,y+20),s[0],font=F(40,True),fill=TX); d.text((70,y+68),s[6] if len(s)>6 else "",font=F(20,True,False),fill=DIM)
            d.text((380,y+38),s[1],font=F(30,True,False),fill=DIM); d.text((500,y+32),s[2],font=F(38,True),fill=r if r!=TX else TX)
            d.text((660,y+32),s[3],font=F(38,True),fill=r if r!=TX else TX); d.text((880,y+40),s[4],font=F(26,True),fill=r if r!=TX else AMB); y+=130
        if p.get("toplam"):
            f=F(48); d.text(((W-d.textlength(p["toplam"],font=f))/2,y+20),p["toplam"],font=f,fill=renk(p.get("toplam_renk","r")))
    elif tur=="cubuk":
        mx=max(abs(s[1]) for s in p["satirlar"]) or 1; y=y0+20
        for s in p["satirlar"]:
            d.text((60,y+10),s[0],font=F(30,True),fill=TX); r=renk(s[3] if len(s)>3 else "a")
            d.rectangle([370,y,W-120,y+52],fill=(22,24,28)); x2=370+int((W-490)*abs(s[1])/mx); d.rectangle([370,y,x2,y+52],fill=r)
            d.text((x2+14,y+10),s[2] if len(s)>2 else str(s[1]),font=F(28,True),fill=r); y+=86
        if p.get("not"): d.text((60,y+30),p["not"],font=F(36),fill=renk(p.get("not_renk","a")))
    elif tur=="cizgi":
        x1,y1,x2,y2=40,y0,W-40,y0+780; kutu(d,x1,y1,x2,y2); sr=p["seri"]; lo,hi=min(sr+[v for v,_,_ in p.get("yatay",[])]),max(sr+[v for v,_,_ in p.get("yatay",[])])
        pad=(hi-lo)*0.15 or 1; lo-=pad;hi+=pad
        X=lambda i:x1+90+(x2-x1-140)*i/(len(sr)-1); Y=lambda v:y2-60-(y2-y1-120)*(v-lo)/(hi-lo)
        for v,t,r in p.get("yatay",[]):
            d.line([(x1+80,Y(v)),(x2-40,Y(v))],fill=renk(r),width=3); d.text((x2-40-d.textlength(t,font=F(26,True)),Y(v)-36),t,font=F(26,True),fill=renk(r))
        d.line([(X(i),Y(v)) for i,v in enumerate(sr)],fill=renk(p.get("cizgi_renk","t")),width=5)
        for i,t,r in p.get("isaretler",[]):
            i=i if i>=0 else len(sr)+i; d.ellipse([X(i)-12,Y(sr[i])-12,X(i)+12,Y(sr[i])+12],outline=renk(r),width=4)
            d.text((X(i)-30,Y(sr[i])-60 if r!="r" else Y(sr[i])+20),t,font=F(30,True),fill=renk(r))
        if p.get("alt_etiket"):
            f=F(36,True); t=p["alt_etiket"]; w=d.textlength(t,font=f); r=renk(p.get("alt_renk","r"))
            kutu(d,(W-w)/2-24,y2+30,(W+w)/2+24,y2+100,ol=r,fill=BG,w=3); d.text(((W-w)/2,y2+44),t,font=f,fill=r)
    elif tur=="kartlar":
        y=y0+10
        for k in p["kartlar"]:
            v=k.get("vurgu"); h=230 if v else 140; kutu(d,40,y,W-40,y+h,ol=AMB if v else LN,fill=(20,17,10) if v else PNL,w=4 if v else 2)
            d.text((70,y+24),k["ad"],font=F(40 if v else 32),fill=TX if v else DIM); d.text((70,y+78 if v else y+70),k.get("alt",""),font=F(24,True,False),fill=DIM)
            f=F(52 if v else 38,True); d.text((W-70-d.textlength(k["deger"],font=f),y+22),k["deger"],font=f,fill=renk(k.get("renk","r")))
            if v and k.get("seri"):
                s=k["seri"]; lo,hi=min(s),max(s); hi=hi if hi>lo else lo+1
                d.line([(80+(W-200)*i/(len(s)-1),y+h-30-(h-140)*(x-lo)/(hi-lo)) for i,x in enumerate(s)],fill=renk(k.get("renk","r")),width=4)
            y+=h+24
    elif tur=="maddeler":
        y=y0+30
        for m in p["maddeler"]:
            t,r=(m if isinstance(m,list) else [m,"t"]); kutu(d,40,y,W-40,y+120,ol=renk(r) if r!="t" else LN,fill=PNL,w=3)
            f=F(40); d.text((80,y+36),t,font=f,fill=renk(r)); y+=145
    elif tur=="son":
        f=F(110); t="TAKİPTE KAL"; d.text(((W-d.textlength(t,font=f))/2,520),t,font=f,fill=AMB)
        f2=F(44); t2="SONRAKİ: "+p.get("sonraki","")
        lines=[];s=""
        for w in t2.split():
            if d.textlength((s+" "+w).strip(),font=f2)>W-160: lines.append(s);s=w
            else: s=(s+" "+w).strip()
        lines.append(s)
        for i,l in enumerate(lines): d.text(((W-d.textlength(l,font=f2))/2,700+i*60),l,font=f2,fill=TX)
        fb=F(56); t="ABONE OL"; w=d.textlength(t,font=fb); kutu(d,(W-w)/2-60,880,(W+w)/2+60,990,ol=RED,fill=RED); d.text(((W-w)/2,898),t,font=fb,fill=TX)
        if p.get("seri"):
            n,top=p["seri"]; x=(W-top*90+30)/2
            for i in range(1,top+1):
                r=AMB if i<=n else LN; kutu(d,x,1060,x+60,1120,ol=r,fill=AMB if i==n else BG,w=3)
                d.text((x+18,1068),str(i),font=F(36,True),fill=BG if i==n else (AMB if i<n else DIM)); x+=90
            t=f"SERİ · {top} BÖLÜM"; d.text(((W-d.textlength(t,font=F(24,True)))/2,1140),t,font=F(24,True),fill=DIM)
def ses(metin,cikis):
    temiz=re.sub(r"\[/?[agrtd]\]","",metin)
    subprocess.run([sys.executable,"-m","piper","-m",MODEL,"-f",cikis,"--length_scale","1.0","--sentence_silence","0.1"],input=temiz.encode(),check=True,capture_output=True)
    with wave.open(cikis) as w: return w.getnframes()/w.getframerate()
def yap(specf,cikis):
    model_hazirla(); spec=json.load(open(specf)); tmp=cikis+"_tmp"; os.makedirs(tmp,exist_ok=True)
    bg=arka(spec.get("baslik","")); klip=[];sesler=[];p={}; adimlar=list(spec["adimlar"])
    if spec.get("sonraki") and not any(a.get("panel",{}).get("tur")=="son" for a in adimlar):
        adimlar.append({"t":"Takipte kal, sonraki bölümde görüşürüz!","ses":"Takipte kal, sonraki bölümde görüşürüz.","panel":{"tur":"son"}})
    toplam=0
    for i,a in enumerate(adimlar):
        if a.get("panel"): p=dict(a["panel"])
        if p.get("tur")=="son": p.setdefault("sonraki",spec.get("sonraki","")); p.setdefault("seri",spec.get("seri"))
        wv=f"{tmp}/{i}.wav"; sure=ses(a.get("ses",a["t"]),wv)+a.get("ek",0.12)
        subprocess.run(["ffmpeg","-y","-v","error","-i",wv,"-af",f"apad,atrim=0:{sure:.3f},aresample=44100","-ac","2",f"{tmp}/p{i}.wav"],check=True); sesler.append(f"{tmp}/p{i}.wav")
        im=bg.copy(); d=ImageDraw.Draw(im); ust(d,spec["baslik"]); panel(d,p); altyazi(d,a["t"]); im.save(f"{tmp}/{i}.png")
        mp=f"{tmp}/{i}.part.mp4"
        subprocess.run(["ffmpeg","-y","-v","error","-framerate",str(FPS),"-i",f"{tmp}/{i}.png","-vf",f"format=yuv420p,loop=-1:1,trim=duration={sure:.3f}","-c:v","libx264","-crf","20","-preset","veryfast","-pix_fmt","yuv420p","-r",str(FPS),mp],check=True)
        os.replace(mp,f"{tmp}/{i}.mp4"); klip.append(f"{tmp}/{i}.mp4"); toplam+=sure
    open(f"{tmp}/v.txt","w").write("".join(f"file '{os.path.abspath(x)}'\n" for x in klip))
    open(f"{tmp}/a.txt","w").write("".join(f"file '{os.path.abspath(x)}'\n" for x in sesler))
    subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",f"{tmp}/v.txt","-c","copy",f"{tmp}/v.mp4"],check=True)
    subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",f"{tmp}/a.txt","-c:a","pcm_s16le",f"{tmp}/a.wav"],check=True)
    # üstte ilerleme çubuğu + hafif ortam sesi (düşük)
    fc=(f"color=c=0xFFC53D:s={W}x8:r={FPS}[bar];[0:v][bar]overlay=x='-W+W*t/{toplam:.3f}':y=0:shortest=1[v];"
        f"[1:a]loudnorm=I=-15:TP=-1.5:LRA=11[s];anoisesrc=c=brown:a=0.02:r=44100,lowpass=f=300,volume=0.25,atrim=0:{toplam:.3f}[n];[s][n]amix=inputs=2:duration=first:normalize=0[a]")
    subprocess.run(["ffmpeg","-y","-v","error","-i",f"{tmp}/v.mp4","-i",f"{tmp}/a.wav","-filter_complex",fc,"-map","[v]","-map","[a]",
        "-c:v","libx264","-crf","20","-preset","veryfast","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-movflags","+faststart",cikis+".part.mp4"],check=True)
    os.replace(cikis+".part.mp4",cikis); print(f"{cikis} {toplam:.1f} sn")
if __name__=="__main__": yap(sys.argv[1],sys.argv[2])
