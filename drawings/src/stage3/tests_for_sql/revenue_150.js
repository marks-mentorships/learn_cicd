// size: 2000x1100
// out: images/stage3/tests_for_sql/revenue_150.png
// Reader gets: three rows go into the query and 150 comes out; 220 means pending rows were counted.
text('bookings',330,230,50);
rect(80,270,500,400);line(80,370,580,370);line(80,470,580,470);line(80,570,580,570);line(330,270,330,670);
text('status',205,335,40,'middle',GREY);text('amount',455,335,40,'middle',GREY);
[['paid','100'],['paid','50'],['pending','70']].forEach(([s,a],i)=>{text(s,205,435+i*100,44);text(a,455,435+i*100,44);});
arrow([[600,470],[680,466],[760,470]]);
rect(780,310,620,320);text('the query',1090,385,46);
lines(['select sum(amount)','from bookings',"where status = 'paid'"],830,465,40,60);
arrow([[1420,470],[1500,466],[1580,470]]);
highlight(1610,390,240,160);
text('150',1730,505,110);
text('the test expects this',1730,600,36,'middle',GREY);
text('220',1730,800,100);line(1620,800,1840,725,{strokeWidth:6});
arrow([[1150,780],[1350,800],[1580,775]],{stroke:BLUE});
text('counts the pending 70 too',1100,850,42,'middle',BLUE);
signature();
