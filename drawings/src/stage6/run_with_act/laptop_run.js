// size: 2000x1150
// out: images/stage6/run_with_act/laptop_run.png
// Reader gets: act on your laptop reads a workflow file and starts one container per job, with nothing sent to GitHub.
text('GitHub',1700,130,54);
rect(1560,60,280,110);
// the unplugged cable
curve([[1700,170],[1704,215],[1696,250]],{stroke:BLUE});
rect(1672,250,48,46,{stroke:BLUE});
line(1684,296,1684,318,{stroke:BLUE}); line(1708,296,1708,318,{stroke:BLUE});
text('unplugged: no push,',1640,235,38,'end',BLUE);
text('and no network in the containers',1640,285,38,'end',BLUE);
highlight(770,610,330,150);
rect(60,360,1880,680);
text('your laptop',90,425,46,'start');
rect(130,500,470,440);
text('demo.yml',365,565,48);
lines(['jobs:','  lint:','    ...','  test:','    ...'],190,645,44,62);
rect(790,620,290,130); text('act',935,710,72);
arrow([[615,690],[700,686],[775,690]]); text('reads',695,655,40);
const job=(y,name,cmd,result)=>{rect(1330,y,550,200);text('container: '+name,1605,y+65,44);
  text(cmd,1605,y+125,40);text(result,1605,y+175,36,'middle',GREY);};
job(440,'lint','uv run ruff check .','Job succeeded');
job(720,'test','uv run pytest -q','Job failed');
arrow([[1095,660],[1200,590],[1315,545]]);
arrow([[1095,710],[1200,780],[1315,820]]);
text('one per job',1225,698,38);
signature();
