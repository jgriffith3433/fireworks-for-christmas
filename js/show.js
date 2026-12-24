/* a test show */
const LINE=['dad','mom','uncle','granny','teen','girl','boy','santa','loner','elf'],WHO={dad:'man',mom:'woman',uncle:'uncle',granny:'granny',teen:'teen',girl:'kid',boy:'kid',santa:'uncle',loner:'man',elf:'teen'};
const lineup=T=>LINE.forEach((n,i)=>person(WHO[n],LOOK[n],T<5?MOVES.look(beat(T),i*.13):MOVES[['pump','hips','pump2','point','sprinkler','running','clap','hero','cabbage','robot'][i]](beat(T),i*.1),{at:[(i-4.5)*.95,0,6],yaw:0,face:{smile:T<5?.3:.8,open:T<5?.25:.3,wow:T<5?.7:0}}));
shot(0,'line up',{eye:[0,1.45,11.6],at:[0,1.05,6],fov:46,len:5,hand:0,who:[0,1.5,6],cast:lineup});
shot(5,'dance',{eye:[0,1.45,11.6],at:[0,1.05,6],fov:46,len:5,hand:0,who:[0,1.5,6],cast:lineup});
LINE.forEach((n,i)=>shot(10+i,n,{eye:T=>{const w=CAST.who[WHO[n]];return[.32,w.eyeL[1]+.02,7.05]},at:()=>{const w=CAST.who[WHO[n]];return[0,w.eyeL[1]-.03,6]},fov:26,len:1,hand:0,focus:1.0,blur:7,near:.05,cast(T){person(WHO[n],LOOK[n],{...MOVES.stand(0,0),hd:[-.06,.12,0]},{at:[0,0,6],face:{smile:.5,open:.12,wow:.3}})}}));
for(const T of[1.75,6.6,...LINE.map((_,i)=>10.2+i)]){shell(T,'peony',[-70,110,130],{c:'#ffd9b0',big:1.3});shell(T+.1,'peony',[110,120,-140],{c:'#4a8cff',c2:'#4a8cff',big:1.4})}
