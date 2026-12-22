// size: 2000x950
// out: images/stage7/dbt_build_in_ci/skip_after_fail.png
// Reader gets: a failed test on stg_listings stops fct_bookings and city_revenue from being built.
const node=(x,name,kind,color)=>{const o=color?{stroke:color}:{};rect(x,330,400,170,o);
  text(name,x+200,405,42,'middle',color||INK);text(kind,x+200,465,36,'middle',GREY);};
highlight(550,320,420,190);
text('dbt build goes from left to right',1000,120,52);
node(60,'raw_listings','seed: OK');
node(560,'stg_listings','view: OK');
node(1060,'fct_bookings','table: SKIP',GREY);
node(1560,'city_revenue','table: SKIP',GREY);
arrow([[470,415],[550,415]]);
arrow([[970,415],[1050,415]],{stroke:GREY});
arrow([[1470,415],[1550,415]],{stroke:GREY});
line(760,520,760,600);
text('test: accepted_values on city',760,660,42);
text('FAIL: Sapa Town',760,725,48,'middle',BLUE);
text('never built',1510,620,44,'middle',GREY);
text('exit code 1, so the check is red',1000,850,46);
signature();
