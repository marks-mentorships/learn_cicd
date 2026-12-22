// size: 2000x1000
// out: images/stage1/lint_sql/templating.png
// Reader gets: the linter reads the SQL after templating, not the Jinja you typed.
const box=(x,w,title,code)=>{rect(x,270,w,330);text(title,x+w/2,200,44);lines(code,x+30,370,36,66);};
highlight(720,240,560,390);
box(40,560,'your model',['SELECT city, revenue',"from {{ ref(",    "  'city_revenue') }}"]);
box(730,540,'after templating',['SELECT city, revenue','from city_revenue']);
box(1400,560,'messages',['CP01  keywords must','      be lower case','LT09  one column','      per line']);
arrow([[610,430],[715,430]]);
arrow([[1280,430],[1385,430]]);
text('templater',665,700,38);
line(665,670,665,460);
text('sqlfluff lint reads the middle box',1000,800,44,'middle',BLUE);
arrow([[1000,750],[1000,645]],{stroke:BLUE});
signature();
