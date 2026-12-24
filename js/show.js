/* a test show */
shot(0,'wide',{eye:[-40,3.2,16],at:[-10,86,-300],fov:50,len:20,hand:.3});
[['kamuro','gold','gold',-70,235,1.25],['peony','red','silver',-205,150,1],['chrys','aqua','violet',95,160,1],['peony','green','gold',185,205,1.1],['brocade','silver','silver',-150,262,.9],['cross','amber','gold',20,120,.9],['willow','gold','gold',120,285,1],['peony','pink','white',-10,175,.8]].forEach(([k,a,b,x,y,big],i)=>shell(1.9+i*.21,k,[x,y,-235-(i%3)*14],{c:a,c2:b,turn:.5,big}));
shell(3.0,'fan',[-150,-2,-215],{c:'gold'});shell(3.0,'fan',[130,-2,-215],{c:'gold'});
