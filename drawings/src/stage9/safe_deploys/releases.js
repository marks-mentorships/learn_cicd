// size: 2000x1100
// out: images/stage9/safe_deploys/releases.png
// Reader gets: current moves to the new release only after the smoke test passes, and can be pointed back.
text('readers open  site/current/stays.duckdb',1000,100,48);
rect(80,480,1840,420);
text('site/releases/',120,545,42,'start',GREY);
const rel=(x,v,a)=>{rect(x,600,400,230);text(v,x+200,690,60);text(a,x+200,765,38,'middle',GREY);};
highlight(1360,590,420,250);
rel(220,'1.2.1','older release');
rel(800,'1.3.0','was live');
rel(1380,'1.4.0','built aside');
rect(1220,200,300,110);text('current',1370,272,52);
arrow([[1450,315],[1545,450],[1580,590]]);
text('smoke test passed,',1600,230,40,'start');
text('so the link moves',1600,285,40,'start');
line(1550,330,1575,360,{strokeWidth:5});line(1575,360,1635,305,{strokeWidth:5});
arrow([[1220,260],[1060,380],[1000,590]],{stroke:BLUE,strokeLineDash:[18,14]});
text('the way back:',600,300,42,'middle',BLUE);
text('point current at 1.3.0',600,355,42,'middle',BLUE);
text('if the build or the test fails, current stays where it was',900,990,44);
signature();
