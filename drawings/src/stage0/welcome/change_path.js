// size: 2000x1000
// out: images/stage0/welcome/change_path.png
// Reader gets: a change passes a gate at each step, and the typo Hanio is stopped by dbt build in the pull request.
const by=420, bh=200;
const box=(x,w,a,b)=>{rect(x,by,w,bh);text(a,x+w/2,by+88,50);text(b,x+w/2,by+150,38,'middle',GREY);};
highlight(800,130,370,150);                      // the gate that stops the typo
box(60,320,'laptop',"An's commit");
box(600,340,'pull request','not merged yet');
box(1140,260,'main','merged');
box(1610,330,'production','readers see it');
const step=(x1,x2)=>arrow([[x1,520],[(x1+x2)/2,516],[x2,520]]);
step(390,590); step(950,1130); step(1410,1600);
const gate=(cx,name,checks)=>{text(name,cx,190,46);lines(checks,cx,250,38,50,'middle');
  line(cx,330,cx,480);line(cx-24,480,cx+24,480);};
gate(490,'pre-commit',['ruff, sqlfluff']);
gate(985,'CI',['pytest, dbt build']);
gate(1505,'deploy',['smoke test']);
text('city = Hanio',770,740,46,'middle',BLUE);
arrow([[900,725],[990,690],[1020,560]],{stroke:BLUE});
text('the data test on city fails, so this change stops here',770,810,40);
signature();
