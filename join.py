# join.py : frames become clips, a contact sheet and a video with the song
import json,glob,os,subprocess as sp,cv2,numpy as np
J=json.load(open('job.json'));ev=J.get('every',1);os.makedirs('out',exist_ok=True);F=sorted(glob.glob('frames/*.jpg'));N=[int(os.path.basename(f)[:5]) for f in F];T=[json.load(open(f)) for f in sorted(glob.glob('frames/time_*.json'))]
cost={}
for t in T:
    for name,a,b,s in t['work']:c=cost.setdefault(name,[0,0]);c[0]+=s;c[1]+=len(range(a,b,ev))
want=[f for _,a,b in J['shots'] for f in range(a,b,ev)];json.dump(dict(name=J['name'],parts=T,cost={k:round(v[0]/max(v[1],1),2) for k,v in cost.items()},missing=sorted(set(want)-set(N))),open('out/times.json','w'),indent=0);open('out/name.txt','w').write(J['name'])
if J.get('sheet',1) and F:
    n=J.get('sheet_n',48);k=sorted(set(np.linspace(0,len(F)-1,min(n,len(F))).astype(int)));I=[]
    for i in k:im=cv2.resize(cv2.imread(F[i]),(384,216),interpolation=cv2.INTER_AREA);cv2.putText(im,'%d  %.2fs'%(N[i],N[i]/24),(6,14),0,.42,(255,255,255),1,cv2.LINE_AA);I.append(im)
    I+=[np.zeros_like(I[0])]*((-len(I))%6);cv2.imwrite('out/sheet.jpg',np.vstack([np.hstack(I[i:i+6]) for i in range(0,len(I),6)]),[cv2.IMWRITE_JPEG_QUALITY,85])
# stills: every frame of the job comes back as a picture, no video
if J.get('stills'):
    os.makedirs('out/stills',exist_ok=True)
    for f in F:cv2.imwrite('out/stills/'+os.path.basename(f),cv2.imread(f),[cv2.IMWRITE_JPEG_QUALITY,90])
    raise SystemExit
# runs of frames that belong together become one video each
runs=[]
for f,n in zip(F,N):
    if runs and n==runs[-1][-1][1]+ev:runs[-1].append((f,n))
    else:runs.append([(f,n)])
fps=24/ev
for i,r in enumerate(runs):
    open('l.txt','w').write(''.join("file '%s'\nduration %.6f\n"%(os.path.abspath(f),1/fps) for f,_ in r));a=r[0][1]/24;o='out/%s%s.mp4'%(J['name'],'' if len(runs)==1 else '_%d'%i)
    inp=['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i','l.txt'];v=['-r','24','-c:v','libx264','-preset','slow','-pix_fmt','yuv420p','-t','%.4f'%(len(r)/fps)];au=J.get('song',1);rate=J.get('rate')      # rate: Mbit a second, in two passes
    q=['-b:v','%.2fM'%rate,'-maxrate','%.2fM'%(rate*1.8),'-bufsize','%.2fM'%(rate*3)] if rate else ['-crf',str(J.get('crf',19))]
    if rate:sp.run(inp+['-map','0:v']+v+q+['-pass','1','-an','-f','null','/dev/null'],check=True)
    sp.run(inp+(['-ss','%.4f'%a,'-i','lights.mp3'] if au else [])+['-map','0:v']+(['-map','1:a','-c:a','aac','-b:a','192k'] if au else [])+v+q+(['-pass','2'] if rate else [])+['-movflags','+faststart',o],check=True)
print(json.dumps(cost))
