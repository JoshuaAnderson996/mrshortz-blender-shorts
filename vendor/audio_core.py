"""python engine/audio_core.py <film> : films/<film>/sfx.py (events) -> audio/{sfx,music,mix}.wav. Spot SFX only, plus a ducked pizzicato bed."""
import json, os, sys, numpy as np, wave, subprocess
from scipy.signal import butter, sosfilt
SR=48000; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D=f"{ROOT}/films/{sys.argv[1]}"; T=json.load(open(D+"/timing.json")); N=T["frames"]*SR//30; R=np.random.default_rng(4)
S={k:[round(a*30),round(b*30)] for k,(a,b) in T["segs"].items()}
def W(seg,i):
    w=[w for w in T["words"] if w[3]==seg]; return round(w[min(i,len(w)-1)][1]*30)
def t_(d): return np.arange(int(d*SR))/SR
def env(n,a=.005,r=.1):
    e=np.ones(n); A=max(1,min(n,int(a*SR))); Q=max(1,min(n,int(r*SR))); e[:A]*=np.linspace(0,1,A); e[-Q:]*=np.linspace(1,0,Q)**2; return e
def filt(x,lo=None,hi=None):
    if lo: x=sosfilt(butter(2,lo,"high",fs=SR,output="sos"),x)
    if hi: x=sosfilt(butter(2,hi,"low",fs=SR,output="sos"),x)
    return x
def sweep(f0,f1,d):
    t=t_(d); return np.sin(2*np.pi*np.cumsum(f0*(f1/f0)**(t/d))/SR)
def whoosh(d=.26,f0=400,f1=2600):
    x=R.standard_normal(int(d*SR)); out=np.zeros_like(x); k=12; n=len(x)//k
    for i in range(k):
        f=f0*(f1/f0)**(i/(k-1)); out[i*n:(i+1)*n]=filt(x,f*.6,f*1.5)[i*n:(i+1)*n]
    return filt(out,200,6000)*np.sin(np.pi*np.linspace(0,1,len(x)))**1.5
def pop(f=520,d=.09): return sweep(f,f*2.2,d)*env(int(d*SR),.002,.07)
def boing(d=.5): t=t_(d); return np.sin(2*np.pi*(180*t+14*np.sin(2*np.pi*9*t)*np.exp(-t*3)/2+60*t*t))*np.exp(-t*5)
def thud(f=70,d=.35): return (sweep(f*2,f*.7,d)+.3*filt(R.standard_normal(int(d*SR)),None,500)*np.exp(-t_(d)*30))*np.exp(-t_(d)*11)
def ding(f=1319,d=.7): t=t_(d); return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*9))*np.exp(-t*5)
def slap(): return filt(R.standard_normal(int(.09*SR)),700,5000)*np.exp(-t_(.09)*50)
def poof(d=.35): return filt(R.standard_normal(int(d*SR)),250,2400)*np.exp(-t_(d)*12)+.5*sweep(500,140,d)*np.exp(-t_(d)*12)
def horn(): t=t_(.5); return sum(np.sign(np.sin(2*np.pi*f*t)) for f in (370,466))*env(len(t),.01,.1)
def engine(d=.9): t=t_(d); return filt(np.sign(np.sin(2*np.pi*62*t*(1+.02*np.sin(2*np.pi*7*t)))),40,420)*env(len(t),.05,.25)
def grains(d,n,lo,hi,k=90):
    x=np.zeros(int(d*SR))
    for _ in range(n):
        i=R.integers(0,len(x)-900); x[i:i+800]+=R.standard_normal(800)*np.exp(-np.arange(800)/k)*(.3+R.random())
    return filt(x,lo,hi)
def crunch(): return grains(.22,14,900,7000)
def crack(): return grains(.5,40,200,5000,140)+np.pad(thud(60,.4),(0,int(.1*SR)))*1.2
def shatter():
    x=grains(.6,40,2500,11000,60);
    for _ in range(24):
        i=R.integers(0,len(x)-3000); tt=np.arange(2800)/SR; x[i:i+2800]+=.35*np.sin(2*np.pi*(2500+R.random()*4000)*tt)*np.exp(-tt*90)
    return x*np.exp(-t_(.6)*4)
def clap(d=.8,n=90): return grains(d,n,900,4500,110)*env(int(d*SR),.02,.3)
def bigclap(): return np.concatenate([slap()]*1)+0
def scream(d=.9,n=7,lo=500):
    t=t_(d); x=np.zeros(len(t))
    for _ in range(n):
        f=lo+R.random()*420; s=np.cumsum(f*(1+.05*np.sin(2*np.pi*(5+R.random()*4)*t+R.random()*6))*(1+.25*np.sin(np.pi*t/d)))/SR; x+=(s%1-.5)
    return filt(filt(x,700,3200),None,3600)*env(len(t),.06,.35)
def cheer(d=1.0): return scream(d,10)*.5+clap(d,60)*.5
def gasp(d=.35): return filt(R.standard_normal(int(d*SR)),900,3800)*(np.linspace(0,1,int(d*SR))**1.5)*env(int(d*SR),.01,.04)
def cry(d=.9): t=t_(d); f=480+160*np.abs(np.sin(np.pi*t*2.4)); return filt(((np.cumsum(f)/SR)%1-.5),600,3000)*np.abs(np.sin(np.pi*t*2.4))**.5*env(len(t),.03,.15)
def alarm(d=.8): t=t_(d); f=np.where((t*6).astype(int)%2==0,880,660); return np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*env(len(t),.01,.1)
def snore(d=.8): t=t_(d); return filt((np.sin(2*np.pi*75*t)>.6)*R.standard_normal(len(t)),120,1100)*np.sin(np.pi*t/d)**1.4
def whistle(d=.5,a=1500,b=700): return sweep(a,b,d)*np.sin(np.pi*t_(d)/d)
def ref(d=.4): t=t_(d); return np.sin(2*np.pi*2350*t+2*np.sin(2*np.pi*32*t))*env(len(t),.01,.05)
def squeak(): return np.concatenate([sweep(900,1700,.07)*env(int(.07*SR),.004,.03),np.zeros(int(.03*SR)),sweep(1600,1000,.08)*env(int(.08*SR),.004,.05)])
def scratch(): t=t_(.35); return filt(R.standard_normal(len(t)),600,4500)*np.abs(np.sin(2*np.pi*5.2*t))*env(len(t),.005,.06)
def gavel(): return thud(150,.2)
def brass(notes=(196,247,294),d=.5): t=t_(d); return sum(filt(2*((f*t)%1)-1,None,2200) for f in notes)*env(len(t),.02,.2)
def fanfare():
    x=np.zeros(int(1.4*SR))
    for f,a,d in [(392,0,.15),(392,.16,.15),(392,.32,.15),(523,.48,.8)]:
        q=brass((f,f*1.25,f*1.5),d); i=int(a*SR); x[i:i+len(q)]+=q
    return x
def sad():
    x=np.zeros(int(1.5*SR))
    for f,a,d in [(311,0,.28),(294,.3,.28),(277,.6,.7)]:
        t=t_(d); q=filt(2*(((f*t+.25*np.sin(2*np.pi*6*t)*(t/d))%1))-1,None,1500)*env(len(t),.03,.2); i=int(a*SR); x[i:i+len(q)]+=q
    return x
def sneeze():
    a=filt(R.standard_normal(int(.16*SR)),900,3500)*np.linspace(0,1,int(.16*SR))**2*.6; b=filt(R.standard_normal(int(.22*SR)),600,6000)*np.exp(-t_(.22)*16)+.4*sweep(700,300,.22)*np.exp(-t_(.22)*14); return np.concatenate([a,b])
def freeze(): t=t_(.7); return (np.sin(2*np.pi*1800*t)*.4+sweep(1400,120,.7))*np.exp(-t*4)+.5*ding(2637,.7)
def unfreeze(): return sweep(120,1500,.35)*env(int(.35*SR),.1,.05)
def chopper(d=1.6): t=t_(d); return filt(R.standard_normal(len(t)),60,900)*(np.sin(2*np.pi*11*t)>.2)*np.sin(np.pi*t/d)
def phone(): t=t_(.8); return np.sin(2*np.pi*np.where((t*20).astype(int)%2==0,1200,1500)*t)*((t%.45)<.3)*env(len(t),.01,.05)
def beep(): t=t_(.36); return np.sign(np.sin(2*np.pi*1900*t))*((t%.12)<.07)
def jingle(back=False):
    x=np.zeros(int(1.7*SR)); ns=[784,659,784,1047,988,784,659]
    if back: ns=ns[::-1]
    for i,f in enumerate(ns):
        q=ding(f,.4); q=q[::-1]*1 if back else q; a=int(i*.2*SR); x[a:a+len(q)]+=q
    return x
def sizzle(): return filt(R.standard_normal(int(.8*SR)),2500,8000)*np.exp(-t_(.8)*3.5)*(.7+.3*np.sin(2*np.pi*23*t_(.8)))
def magic():
    x=np.zeros(int(.8*SR))
    for i,f in enumerate([1047,1319,1568,2093,2637]):
        q=ding(f,.4); a=int(i*.07*SR); x[a:a+len(q)]+=q
    return x
def sing():
    x=np.zeros(int(1.2*SR))
    for i,f in enumerate([523,587,659,784]):
        t=t_(.32); q=np.sin(2*np.pi*f*t+.5*np.sin(2*np.pi*6*t))*env(len(t),.04,.12); a=int(i*.26*SR); x[a:a+len(q)]+=q
    return x
def dance(d=1.0):
    x=np.zeros(int(d*SR))
    for i in range(int(d/.25)):
        q=thud(65,.16); a=int(i*.25*SR); x[a:a+len(q)]+=q*1.0; h=filt(R.standard_normal(int(.05*SR)),5000)*np.exp(-t_(.05)*70); b=a+int(.125*SR)
        if b+len(h)<len(x): x[b:b+len(h)]+=h*.7
    return x
def crank(): return grains(.3,20,400,3000,50)
def flap(): t=t_(.6); return filt(R.standard_normal(len(t)),300,2500)*np.abs(np.sin(2*np.pi*11*t))*env(len(t),.03,.3)
def cough(): return np.concatenate([filt(R.standard_normal(int(.12*SR)),250,1600)*np.exp(-t_(.12)*22),np.zeros(int(.07*SR)),filt(R.standard_normal(int(.14*SR)),250,1500)*np.exp(-t_(.14)*20)])
def step(): return thud(110,.12)
def zap(): t=t_(.45); return filt(np.sign(np.sin(2*np.pi*97*t))*R.standard_normal(len(t)),300,5000)*(R.random(len(t))>.3)*env(len(t),.005,.15)
def splat(): return filt(R.standard_normal(int(.2*SR)),150,1800)*np.exp(-t_(.2)*18)+.6*np.pad(sweep(300,90,.15),(0,int(.05*SR)))[:int(.2*SR)]
def tick(): return filt(R.standard_normal(int(.02*SR)),2000,8000)*np.exp(-t_(.02)*250)
def heart(): return np.concatenate([thud(55,.16),thud(48,.22)*.8])
def bell(f=110,d=4.0):
    t=t_(d); return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*(1.2+k*.9)) for k,a in [(.5,.5),(1,1),(1.19,.6),(1.56,.4),(2,.5),(2.51,.3),(3.01,.2)])*env(len(t),.004,.6)
def rewind(d=1.2): t=t_(d); f=1800*np.exp(-t*2.6)+120; return (np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*.4+grains(d,90,800,6000,40)*.6)*env(len(t),.02,.2)
def glitch(d=.6):
    x=np.zeros(int(d*SR))
    for i in range(0,len(x),int(.05*SR)):
        if R.random()<.6: n=int(.05*SR); tt=np.arange(n)/SR; x[i:i+n]=(np.sign(np.sin(2*np.pi*(200+R.random()*2000)*tt))*.5+R.standard_normal(n)*.5)[:len(x)-i]
    return filt(x,150,7000)
def paper(d=.5): return grains(d,30,1500,9000,25)*env(int(d*SR),.02,.15)
def deep(d=3.0): t=t_(d); return (np.sin(2*np.pi*np.cumsum(55*np.exp(-t*.3))/SR)+.5*np.sin(2*np.pi*36*t))*np.exp(-t*1.1)+.5*filt(R.standard_normal(len(t)),None,300)*np.exp(-t*4)
def hum(d=1.6): t=t_(d); return (np.sin(2*np.pi*100*t)+.5*np.sin(2*np.pi*200*t)+.25*np.sin(2*np.pi*300*t))*env(len(t),.2,.4)*(1+.2*np.sin(2*np.pi*4*t))
def slide(d=.4): return whistle(d,500,1600)
sfx=np.zeros(N+SR*3)
def put(x,f,g=.3):
    if isinstance(f,str):
        a=f.split(":"); f=W(a[0],int(a[1])) if len(a)>1 else S[a[0]][0]
    i=max(0,int(f*SR/30)); e=min(len(sfx),i+len(x)); p=np.max(np.abs(x))+1e-9; sfx[i:e]+=x[:e-i]/p*g
G=dict(globals()); G.update(quiet=[],BARS=24,KEY=0,STYLE=0); exec(open(D+"/sfx.py",encoding="utf8").read(),G)
sfx=np.tanh(filt(sfx[:N],35,None)); bars,KEY,STYLE=G["BARS"],G["KEY"],G["STYLE"]
def fr(q):
    if isinstance(q,str):
        a=q.split(":"); return W(a[0],int(a[1])) if len(a)>1 else S[a[0]][0]
    return q
qs=[(fr(a)/30-.1,fr(b)/30-.1) for a,b in G["quiet"]]; quiet=lambda s:any(a<s<b for a,b in qs)
spb=N/SR/(bars*4); mus=np.zeros(N+SR*2)
def pluck(f,d=.35,br=1): t=t_(d); return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*2*f*t)*np.exp(-t*14)+.25*np.sin(2*np.pi*4*f*t)*np.exp(-t*30)*br)*np.exp(-t*9)*env(len(t),.003,.08)
def mput(x,beat,g):
    i=int(beat*spb*SR)
    if i<N: mus[i:i+len(x)]+=x[:len(mus)-i]*g
mf=lambda m:440*2**((m+KEY-69)/12)
CH=[[(48,[60,64,67]),(45,[57,60,64]),(53,[60,65,69]),(43,[59,62,67])],[(48,[60,64,67]),(53,[60,65,69]),(50,[62,65,69]),(43,[59,62,67])],[(45,[57,60,64]),(50,[57,62,65]),(52,[56,59,64]),(45,[57,60,64])]][STYLE%3]
ME=[[[72,None,76,None,79,76,None,74],[72,None,69,None,72,None,76,None],[77,None,76,74,None,72,None,69],[71,None,74,None,79,None,77,74]],[[76,76,None,79,None,76,72,None],[77,None,81,None,77,None,74,None],[74,74,None,77,None,74,69,None],[71,None,72,None,74,None,79,None]],[[69,None,72,None,71,69,None,64],[69,None,74,None,72,None,69,None],[68,None,71,None,76,None,74,71],[72,None,71,None,69,None,None,None]]][STYLE%3]
for b in range(bars):
    root,c=CH[b%4]
    for q in range(4):
        s=(b*4+q)*spb; bt=b*4+q
        if quiet(s):
            if q==0: mput(pluck(mf(root),.9,0),bt,.35); mput(pluck(mf(c[1]+12),.8,0),bt,.12)
            continue
        mput(pluck(mf(root if q%2==0 else root+7),.4,0),bt,.5)
        for n in c: mput(pluck(mf(n),.16),bt+.5,.13)
        for e in (0,1):
            m=ME[b%4][q*2+e]
            if m and (b%8<6 or b%2==0): mput(pluck(mf(m),.3),bt+e*.5,.22)
        mput(filt(R.standard_normal(int(.04*SR)),6000,None)*np.exp(-t_(.04)*90),bt+.5,.07)
        if q%2==0: mput(thud(60,.15),bt,.22)
mus[:SR]+=mus[N:N+SR]; mus=filt(mus[:N],60,9000); mus/=np.max(np.abs(mus))
if G.get("SCORE"):
    # dark mystery score: detuned low drone opening with the intensity curve, glassy high tone, clock-tick pulse, heartbeat when tense
    tt=np.arange(N)/SR; kp=sorted((fr(a)/30, v) for a, v in G["SCORE"]); I=np.maximum(np.interp(tt,[k[0] for k in kp],[k[1] for k in kp]),G.get("FLOOR",0))
    saw=lambda f: 2*((f*tt)%1)-1
    root=G.get("ROOT",55.0); pad=sum(saw(root*m*(1+d)) for m in (1,1.5,2) for d in (-.003,0,.0035))/9
    dark=filt(pad,30,170); bright=filt(pad,40,1100)
    m=dark*(.5+.5*np.minimum(1,I*2))+bright*np.clip(I-.35,0,1)*1.3
    m+=.08*np.sin(2*np.pi*root*16*tt+.8*np.sin(2*np.pi*.13*tt))*(.6+.4*np.sin(2*np.pi*.21*tt))*np.minimum(1,I*3)
    for tk in G.get("TICKS",[]):
        a,b,step=fr(tk[0])/30,fr(tk[1])/30,tk[2]
        for s0 in np.arange(a,b,step):
            i=int(s0*SR); q=tick()*.9+.25*thud(900,.04)[:int(.02*SR)].sum()*0; mus2=q; m[i:i+len(mus2)]+=mus2[:max(0,N-i)]*(.5 if step>0 else .5)
    for hb in G.get("HEART",[]):
        a,b=fr(hb[0])/30,fr(hb[1])/30
        for s0 in np.arange(a,b,60/70):
            q=heart()*.6; i=int(s0*SR); m[i:i+len(q)]+=q[:max(0,N-i)]
    for rs in G.get("RISERS",[]):
        a,b=fr(rs[0])/30,fr(rs[1])/30; n=int((b-a)*SR); q=filt(R.standard_normal(n),300,9000)*np.linspace(0,1,n)**2.5*.5+.3*sweep(110,880,(b-a))[:n]*np.linspace(0,1,n)**2; i=int(a*SR); m[i:i+n]+=q[:max(0,N-i)]
    m*=np.convolve(np.minimum(1,I*6),np.ones(2400)/2400,"same")
    mus=m/np.max(np.abs(m))
w=wave.open(D+"/voice/voice.wav"); v=np.frombuffer(w.readframes(w.getnframes()),"<i2")/32768; v=np.pad(v,(0,max(0,N-len(v))))[:N]
k=int(.06*SR); g=np.convolve((np.abs(v)>.02).astype(float),np.ones(k)/k,"same"); g=np.minimum(1,g*3); a=int(.15*SR); g=np.convolve(g,np.ones(a)/a,"same")
music=mus*G.get("MLV",.36)*(1-G.get("DUCK",.68)*g); sx=sfx*.62*(1-.22*g)
def save(n,x): o=wave.open(f"{D}/audio/{n}.wav","wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(x,-1,1)*32767).astype("<i2").tobytes()); o.close()
save("music",music); save("sfx",sx); save("raw",(v+music+sx)*.7)
j=subprocess.run(["ffmpeg","-i",D+"/audio/raw.wav","-af","loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json","-f","null","-"],capture_output=True,text=True).stderr; J=json.loads(j[j.rindex("{"):j.rindex("}")+1])
subprocess.run(["ffmpeg","-y","-v","error","-i",D+"/audio/raw.wav","-af",f"volume={-14-float(J['input_i'])}dB,alimiter=limit=0.84:level=0:attack=3:release=60","-ar","48000","-ac","2",D+"/audio/mix.wav"]); print(sys.argv[1],"audio ok",J["input_i"])
