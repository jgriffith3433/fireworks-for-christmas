# plan.py : cuts the work into parts that should all take equally long
import json,os
J=json.load(open('job.json'));C=json.load(open('cost.json')) if os.path.exists('cost.json') else {};n=J['parts'];ev=J.get('every',1);q=J['size'][0]*J['size'][1]*J.get('base',1)**2*(J['spp']+4)/(960*540*16)
# seconds a frame of each shot takes, and what it costs to set it up
W=[];
for name,a,b in J['shots']:
    c=C.get(name,7.)*q+1.
    for f in range(a,b,ev):W.append((name,f,c))
tot=sum(w[2] for w in W);per=tot/n;P=[[] for _ in range(n)];acc=0
for name,f,c in W:
    k=min(n-1,int(acc/per));acc+=c;p=P[k]
    if p and p[-1][0]==name:p[-1][2]=f+ev
    else:p.append([name,f,f+ev])
print('parts='+json.dumps([dict(id=i,work=p) for i,p in enumerate(P) if p]))
