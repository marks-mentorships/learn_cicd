// size: 2000x1000
// out: images/stage5/jobs_and_matrix/lanes.png
// Reader gets: lint and the two test runs start together, and warehouse waits for all of them to be green.
text('one push, one run',80,110,48,'start');
const lane=(y,name,cmd)=>{rect(380,y,800,170);text(name,420,y+70,48,'start');text(cmd,420,y+132,38,'start',GREY);
  arrow([[110,500],[250,(500+y+85)/2],[360,y+85]]);
  arrow([[1190,y+85],[1320,(y+85+500)/2],[1440,500]]);};
highlight(1455,370,470,270);
lane(190,'lint','ruff check, ruff format');
lane(420,'test (3.12)','pytest on Python 3.12');
lane(650,'test (3.13)','pytest on Python 3.13');
text('start',14,512,36,'start',GREY);
rect(1460,380,450,240);text('warehouse',1685,470,52);text('dbt build',1685,535,40,'middle',GREY);
text('needs: [lint, test]',1685,595,38,'middle',BLUE);
text('one red lane: warehouse is skipped',1000,920,42);
signature();
