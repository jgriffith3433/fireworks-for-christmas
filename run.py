# run.py : one machine's share of the film
import os,json,time,sys;t0=time.time();os.chdir('/home/claude/film');sys.path.insert(0,'/home/claude/film')
import film,shots
J=json.load(open('job.json'));os.environ['BASE']=str(J.get('base',1));P=json.loads(os.environ['PART']);W,H=J['size'];log=[];os.makedirs('frames',exist_ok=True);ok=True
for name,a,b in P['work']:
    t=time.time()
    try:film.render(name,getattr(shots,name),a,b,'/home/claude/film/frames',W,H,J['spp'],J.get('every',1))
    except Exception:
        import traceback;traceback.print_exc();ok=False
    log.append([name,a,b,round(time.time()-t,1)])
json.dump(dict(id=P['id'],start=round(t0),seconds=round(time.time()-t0,1),work=log,cpus=os.cpu_count()),open('frames/time_%03d.json'%P['id'],'w'));print(log);sys.stdout.flush();os._exit(0 if ok else 1)
