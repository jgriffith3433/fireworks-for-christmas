/* The cast: people you have met */
const LOOK={
  dad:{skin:'#e3ab86',hair:'#4a3423',cap:.30,tache:1,stubble:.35,top:'#596069',top2:'#23282f',wear:3,puff:.012,legs:'#33476b',boots:'#4a3322',eyes:'#40566a',on:{glasses:{c:'#2b2320'}},party:{wear:1,top:'#b3141f',top2:'#f4efe2',legs:'#33476b',on:{elfhat:{c:'#0f7a3d',c2:'#c01822'}}}},
  mom:{skin:'#d99a74',hair:'#5a2f1a',long:1.32,cap:.55,curl:.35,top:'#3f4750',top2:'#c9c4ba',wear:2,puff:.034,legs:'#22242c',boots:'#5a4030',gloves:'#8a857c',on:{earmuffs:{c:'#b9b4aa',c2:'#6a6458'}},party:{wear:1,top:'#0f7a4a',top2:'#fff2d8',legs:'#22242c',on:{antlers:{c:'#8a5a30'}}}},
  uncle:{skin:'#e8a988',red:.9,hair:'#6b5a4a',cap:.2,tache:1,stubble:.5,top:'#54493f',top2:'#6f6356',wear:0,puff:.02,legs:'#3c3630',boots:'#2a211c',on:{beanie:{c:'#3a3f45',c2:'#50565d'}},party:{wear:1,top:'#0b6b3a',top2:'#ffe9b0',legs:'#7a1220',on:{antlers:{c:'#8a5a30'}}}},
  granny:{skin:'#ecbfa2',red:.8,hair:'#d9d6d2',cap:1.15,curl:1,top:'#716a78',top2:'#a9a2b0',wear:0,puff:.022,legs:'#5a4a5c',skirt:.42,boots:'#6a4a3a',on:{glasses:{c:'#c9a24a'}},party:{wear:7,top:'#ff2f8e',top2:'#35e0d0',legs:'#5b2ad0',on:{headband:{c:'#35e0d0',c2:'#ff2f8e'}}}},
  teen:{skin:'#d8a07c',red:.35,hair:'#1d1712',cap:.55,curl:.25,top:'#3a3f47',top2:'#22252a',wear:5,puff:.026,legs:'#23262d',boots:'#c9ccd2',eyes:'#3a2a1c',party:{wear:7,top:'#14c9d8',top2:'#ff3f9a',legs:'#ffd23a',on:{shades:{c:'#ff3f9a'},headband:{c:'#ffd23a',c2:'#ff3f9a'}}}},
  girl:{skin:'#f0bd9c',red:1,hair:'#a8622c',long:.86,cap:.35,top:'#ffd7e2',top2:'#ff7fa6',wear:6,puff:.006,legs:'#ff9dbb',boots:'#d42a4a',eyes:'#3d5a35',party:{wear:2,top:'#ffc21a',top2:'#ffffff',puff:.05,legs:'#ff9dbb',on:{beanie:{c:'#ffc21a',c2:'#ffffff'},scarf:{c:'#e23b4e',c2:'#ffffff'}}}},
  boy:{skin:'#b87a52',red:.5,hair:'#17110d',cap:2.42,curl:.2,top:'#33404f',top2:'#5a6673',wear:2,puff:.036,legs:'#2c2e36',boots:'#6a5a40',gloves:'#4a535e',on:{beanie:{c:'#4b5866',c2:'#8c97a3'}},party:{wear:1,top:'#1c5fc4',top2:'#ffffff',legs:'#d8322c',on:{elfhat:{c:'#1a9a4a',c2:'#d8322c'}}}},
  santa:{skin:'#eab196',red:1,hair:'#f4f4f2',cap:.35,long:1.56,top:'#b30f18',top2:'#f4f0e8',wear:4,puff:.045,legs:'#b30f18',boots:'#15110f',gloves:'#f4f0e8',eyes:'#3a5f7a',shine:0,on:{santabeard:{}}},
  loner:{skin:'#d9a27e',red:.3,hair:'#2f2620',cap:.6,curl:.5,stubble:.8,top:'#6f7680',top2:'#8c949e',wear:6,puff:.012,legs:'#59606a',boots:'#7a6a55',party:{wear:1,top:'#d2691e',top2:'#fff3dc',legs:'#59606a',on:{scarf:{c:'#c01822',c2:'#f4efe2'},beanie:{c:'#c01822',c2:'#f4efe2'}}}},
  elf:{skin:'#efc4a4',red:.9,hair:'#c77a2c',cap:.4,top:'#0f7a3d',top2:'#ffd23a',wear:8,puff:.012,legs:'#c01822',boots:'#5a3a1a',gloves:'#e8e2d0',on:{elfhat:{c:'#0f7a3d',c2:'#c01822'}}},
};

/* everybody else: a few hundred strangers, grey until something lands on them */
const pick=(r,a)=>a[Math.floor(r()*a.length)],SKINS=['#f0c4a6','#e3ab86','#d8a07c','#c58a62','#a8714c','#8a5638','#6b4229','#eab99a'],HAIRS=['#17110d','#2f2620','#4a3423','#6b4a30','#8a8a8c','#a8622c','#c9a060'],DULL=['#3a4048','#4a4a50','#2f353d','#55504a','#3d4450','#5c5a58','#46403a','#2b2f36'],LOUD=['#e0202c','#0f8a45','#ff2f8e','#14b9d8','#ffb81c','#7a2ad8','#ff6a1a','#1c5fe0'],LIGHT_=['#fff3dc','#ffffff','#ffe27a','#35e0d0'];
const EXTRAS=[];
function extra(i){if(EXTRAS[i])return EXTRAS[i];const r=dice(900+i),who=['man','woman','teen','woman','man','uncle','granny','kid'][i%8],lady=who=='woman'||who=='granny'||(who=='kid'&&r()<.5)||(who=='teen'&&r()<.4),loud=pick(r,LOUD);let l2=pick(r,LIGHT_);
  return EXTRAS[i]={who,look:{skin:pick(r,SKINS),red:.4+r(.5),hair:who=='granny'?'#d4d1cd':pick(r,HAIRS),cap:who=='granny'?1.1:.3+r(.4),curl:who=='granny'?1:r(.8),long:lady&&who!='granny'?1.2+r(.2)-(who=='kid'?.35:0):0,tache:!lady&&who!='kid'&&r()<.3?1:0,stubble:!lady&&who!='kid'?r(.8):0,top:pick(r,DULL),top2:pick(r,DULL),wear:pick(r,[2,2,0,3,5,2]),puff:who=='kid'?.03:.026,legs:pick(r,DULL),boots:pick(r,['#2a211c','#4a3322','#20242a']),gloves:r()<.7?pick(r,DULL):undefined,skirt:who=='granny'?.42:undefined,
    on:r()<.62?{[pick(r,['beanie','beanie','cap','earmuffs'])]:{c:pick(r,DULL),c2:pick(r,DULL)}}:{},
    party:{wear:pick(r,[1,1,7,1,1]),top:loud,top2:l2,legs:pick(r,[...LOUD,'#23262d','#33476b']),on:{[pick(r,['antlers','elfhat','headband','paperhat','beanie','rednose','antlers','elfhat'])]:{c:pick(r,LOUD),c2:pick(r,LIGHT_)}}}}}}
/* other towns, other clothes, same people really */
function local(i,kind){const k=kind+i;if(local[k])return local[k];const r=dice(i*13+kind.length*77),e=extra(i+40),b=e.look,L={...b,party:undefined,on:{}};
  if(kind=='cowboy')Object.assign(L,{wear:3,top:pick(r,['#b03a24','#2c5a8a','#c08a2a','#3a7a4a']),top2:'#efe4cf',legs:'#33476b',boots:'#6a4022',gloves:undefined,on:{cowboy:{c:pick(r,['#6a4a2e','#3a2c22','#b08a5a']),c2:'#c01822',big:1.0}}});
  if(kind=='surfer')Object.assign(L,{wear:1,top:pick(r,['#ff5a3a','#12b0c8','#ffb81c','#e83a8a']),top2:'#fff3dc',puff:.004,legs:pick(r,['#12b0c8','#ff5a3a','#ffd23a']),boots:'#d8a07c',gloves:undefined,on:{shades:{c:pick(r,LOUD)}}});
  if(kind=='fisher')Object.assign(L,{wear:8,top:'#f0b81c',top2:'#f0b81c',puff:.03,legs:'#e0a818',boots:'#1d3a2a',gloves:'#d86a1c',on:{beanie:{c:pick(r,['#1c3a6a','#8a1a22','#2a5a3a']),c2:'#d8d2c4'}}});
  if(kind=='polar')Object.assign(L,{wear:2,top:pick(r,['#e8591c','#d8322c']),top2:'#f3efe6',puff:.05,legs:'#1d2a3a',boots:'#e9e4d8',gloves:'#1a1c20',on:{beanie:{c:'#1d2a3a',c2:'#f3efe6'},shades:{c:'#1a1c20'}}});
  return local[k]={who:kind=='surfer'?['man','woman','teen'][i%3]:e.who=='kid'?'teen':e.who,look:L}}
