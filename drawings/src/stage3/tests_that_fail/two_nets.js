// size: 2000x1300
// out: images/stage3/tests_that_fail/two_nets.png
// Reader gets: the same two bugs fall through a weak test and are caught by sharp tests.
const bug=(x,y,label)=>{ell(x,y,110,80,{fill:INK,fillStyle:'hachure',strokeWidth:2.6});
  [-1,1].forEach(s=>[-22,0,22].forEach(d=>line(x+s*52,y+d,x+s*84,y+d*1.6,{strokeWidth:2.4})));
  text(label,x,y+90,34);};
const net=(x,y,w,h,step)=>{for(let i=0;i<=w;i+=step)line(x+i,y,x+i,y+h,{strokeWidth:2.4,roughness:0.9});
  for(let j=0;j<=h;j+=step)line(x,y+j,x+w,y+j,{strokeWidth:2.4,roughness:0.9});};
rect(580,50,840,200);text('count_nights',1000,120,52);
text('bug 1: one night too many',1000,175,36);text('bug 2: accepts a same-day booking',1000,220,36);
arrow([[640,260],[520,300],[490,370]]);arrow([[1360,260],[1480,300],[1510,370]]);
// weak
text('weak test',490,430,50);text('assert nights > 0',490,485,40,'middle',GREY);
net(90,620,800,200,200);
arrow([[290,540],[290,720],[290,920]],{strokeWidth:2.4});arrow([[690,540],[690,720],[690,920]],{strokeWidth:2.4});
bug(290,990,'bug 1');bug(690,990,'bug 2');
text('both get through: the test stays green',490,1170,40);
// sharp
highlight(1110,385,800,115);
text('sharp tests',1510,430,50);text('== 5  and  pytest.raises',1510,485,40,'middle',GREY);
bug(1310,610,'');bug(1710,610,'');text('bug 1',1310,540,34);text('bug 2',1710,540,34);
net(1110,680,800,200,40);
text('both are caught: the test turns red',1510,1170,40);
signature();
