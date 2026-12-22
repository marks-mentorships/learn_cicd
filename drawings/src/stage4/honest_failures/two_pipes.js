// size: 2000x1150
// out: images/stage4/honest_failures/two_pipes.png
// Reader gets: the same failing test gives a green step without pipefail and a red step with it.
text('uv run pytest | tee test-report.txt',1000,90,52);
const row=(y,title,result,note)=>{
  text(title,60,y,46,'start');
  rect(60,y+50,420,160); text('pytest',270,y+120,48); text('exit 1',270,y+180,40,'middle',GREY);
  arrow([[500,y+130],[640,y+126],[780,y+130]]); text('output',640,y+100,34,'middle',GREY);
  rect(800,y+50,420,160); text('tee',1010,y+120,48); text('exit 0',1010,y+180,40,'middle',GREY);
  arrow([[1240,y+130],[1330,y+128],[1420,y+130]]);
  text(result,1700,y+120,46); text(note,1700,y+185,38,'middle',GREY);
};
highlight(1460,300,480,120);
row(220,'no shell: line, so bash -e','the step reports 0','green: nobody looks');
line(60,560,1940,560,{strokeWidth:2});
row(660,'shell: bash, so bash -eo pipefail','the step reports 1','red: the failure shows');
arrow([[270,900],[700,1000],[1500,940],[1630,880]],{stroke:BLUE});
text('pipefail keeps the failure of pytest',800,1040,40,'middle',BLUE);
signature();
