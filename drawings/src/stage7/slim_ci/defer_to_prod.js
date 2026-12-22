// size: 2000x1150
// out: images/stage7/slim_ci/defer_to_prod.png
// Reader gets: only the changed city_revenue is built in ci, and its ref reads fct_bookings from prod.
const node=(x,y,name,o={})=>{rect(x,y,420,130,o);text(name,x+210,y+80,42);};
text('prod schema: built by the last deploy',60,150,46,'start');
node(60,220,'stg_bookings');
node(60,400,'stg_listings');
node(700,310,'fct_bookings');
node(1340,310,'city_revenue');
arrow([[490,285],[690,350]]); arrow([[490,465],[690,400]]); arrow([[1130,375],[1330,375]]);
line(60,640,1940,640,{stroke:GREY});
text('ci schema: built by the pull request',60,730,46,'start');
highlight(1325,845,450,160);
node(1340,860,'city_revenue');
text('the only model that changed',1550,1060,40);
arrow([[1330,900],[1100,760],[950,450]],{stroke:BLUE,strokeLineDash:[18,14]});
text('--defer: ref reads prod.fct_bookings',990,860,42,'end',BLUE);
text('nothing else is built in ci',60,940,40,'start',GREY);
signature();
