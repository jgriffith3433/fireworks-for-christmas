# band.py : turns free recordings into a band. Every note is trimmed, measured and tuned once, then kept in band.pkl
# The recordings are by Versilian Studios and in the public domain (CC0). They are too big to keep here:
#   git clone https://github.com/sgossner/VSCO-2-CE samples/VSCO-2-CE
#   git clone https://github.com/sgossner/VCSL samples/VCSL
#   SAMPLES=samples python3 band.py       (needs numpy, scipy, numba and ffmpeg)
import numpy as np,glob,re,os,subprocess,pickle
from concurrent.futures import ThreadPoolExecutor
SR=44100;S=os.environ.get('SAMPLES','/home/claude/samples')+'/';V=S+'VSCO-2-CE/';C=S+'VCSL/Idiophones/Struck Idiophones/';M=S+'VCSL/Membranophones/Struck Membranophones/';OUT=os.environ.get('BAND','/home/claude/fw/band.pkl')
PC={'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}
def load(p):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ar',str(SR),'-ac','2','-'],capture_output=True).stdout;return np.frombuffer(r,np.float32).reshape(-1,2).copy()
def trim(x,th=.03):
    m=np.abs(x).max(1);k=64;e=np.sqrt(np.convolve(m**2,np.ones(k)/k,'same'));i=int(np.argmax(e>e[:SR*3].max()*th));return x[max(0,i-int(.003*SR)):]
def pitch(x,guess):
    """how far, in semitones, the recording is from the note it should be"""
    m=x.mean(1);a=int(.10*SR);y=m[a:a+int(.9*SR)]
    if len(y)<SR*.15:y=m
    y=(y-y.mean())*np.hanning(len(y));N=1<<18;F=np.abs(np.fft.rfft(y,N));f0=440*2**((guess-69)/12);best=(0,-1)
    for c in np.arange(-.9,.9,.01):
        f=f0*2**(c/12);s=sum(F[int(round(f*h*N/SR))]/h**.3 for h in(1,2,3) if f*h<SR/2.2)
        if s>best[1]:best=(c,s)
    return best[0]
def inst(files,shift,sec,held=0,snap=1):
    def one(p):
        b=os.path.basename(p);g=re.search(r'_([A-G]#?)(-?\d)[_.]',b);n=PC[g[1]]+12*(int(g[2])+shift);x=trim(load(p))[:int(sec*SR)];d=pitch(x,n);d=d if abs(d)<.6 else 0.
        k=min(len(x),int(.2*SR));x[-k:]*=np.linspace(1,0,k)[:,None];a,e=(int(.2*SR),int(1.2*SR)) if held else (0,int(.25*SR));r=np.sqrt((x[a:e]**2).mean());return(n,float(d),(x/max(r,1e-5)*.1).astype(np.float32),b)
    with ThreadPoolExecutor(4) as ex:o=list(ex.map(one,files))
    o.sort(key=lambda q:(q[0],q[3]));return o
def hits(files,sec=3):
    o=[]
    for p in files:
        x=trim(load(p),.05)[:int(sec*SR)];k=min(len(x),int(.05*SR));x[-k:]*=np.linspace(1,0,k)[:,None];o.append((x/np.abs(x).max()).astype(np.float32))
    return o
def G(r,p):return sorted(glob.glob(r+p))
if __name__=='__main__':
    old=pickle.load(open('/home/claude/music/inst.pkl','rb'))['I'];B={k:old[k] for k in('piano','harp','violins','violas','cellos','bass','vpizz','cpizz','clarinet','flute','horn','mute','marimba','vibes')}
    B['trumpet']=inst(G(V,'Brass/Trumpet/susvib/*'),2,5,1);B['tstab']=inst([p for p in G(V,'Brass/Trumpet/stac/*') if '_v3_' in p],2,1.2);B['tbone']=inst([p for p in G(V,'Brass/Tenor Trombone/sus/*') if '_v2_' in p],2,5,1);B['tbstab']=inst([p for p in G(V,'Brass/Tenor Trombone/stac/*') if '_v4_' in p or '_v3_' in p],2,1.2)
    B['vspic']=inst([p for p in G(V,'Strings/Violin Section/Spic/*') if re.search('_v[23]_',p) or '_f_' in p] or G(V,'Strings/Violin Section/Spic/*'),2,.9);B['cspic']=inst(G(V,'Strings/Cello Section/spic/*'),2,.9)
    B['glock']=inst(G(C,'Glockenspiel/*medium*'),1,3);B['bells']=inst(G(C,'Tubular Bells 1/*_f*'),1,6);B['chime']=inst(G(C,'Hand Chimes/*'),1,5)
    for k in('trumpet','tstab','tbone','tbstab','vspic','cspic','glock','bells','chime'):print(k,len(B[k]),[(q[0],round(q[1],2)) for q in B[k]][:26])
    P={'sleigh':hits(G(C,'Sleigh Bells/*Hit*')+G(C,'Sleigh Bells/*hit*'),1),'shakeb':hits(G(C,'Sleigh Bells/*shake*'),3),'claps':hits(G(C,'Claps/Clap_*'),.8),'solo':hits(G(C,'Claps/Solo*'),.5),'hat':hits(G(C,'Hi-Hat Cymbal/*HitC_v2*')+G(C,'Hi-Hat Cymbal/*HitC_v3*'),.4),'open':hits(G(C,'Hi-Hat Cymbal/*HitLoose*')+G(C,'Hi-Hat Cymbal/*HitO_*'),1),'tamb':hits(G(C,'Tambourine 1/*Hit*'),.7),'tshake':hits(G(C,'Tambourine 1/*Shake*'),.6),'crash':hits(G(C,'Clash Cymbals 1/*ff*')+G(C,'Suspended Cymbal 1/*hit_fff*'),5),'swell':hits(G(C,'Suspended Cymbal 1/*cresc_2s*')+G(C,'Suspended Cymbal 1/*cresc_4s*'),6),'tree':hits(G(C,'Mark Trees/Legacy/*'),6),'snare':hits(G(M,'Snare Drum, Modern 1/*HitSN_v7*')+G(M,'Snare Drum, Modern 1/*HitSN_v5*'),.6),'timp':[]}
    print({k:(len(v),[round(len(x)/SR,2) for x in v]) for k,v in P.items()});pickle.dump({'I':B,'P':P},open(OUT,'wb'),4)
