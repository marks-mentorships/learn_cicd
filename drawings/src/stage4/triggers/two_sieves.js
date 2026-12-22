// size: 2000x1450
// out: images/stage4/triggers/two_sieves.png
// Reader gets: the base branch and the changed files must both pass before the workflow starts, and a ! pattern takes a file out again.
text('a pull request into main changes two files',1000,90,48);
rect(330,140,640,100); text('fct_bookings.sql',650,205,42);
rect(1100,140,620,100); text('warehouse/README.md',1410,205,42);
text('(a model, in warehouse/models/marts/)',650,285,34,'middle',GREY);
arrow([[650,305],[800,400]]); arrow([[1410,260],[1200,400]]);
const sieve=(y,h)=>{line(150,y,420,y+h);line(1850,y,1580,y+h);for(let x=440;x<1580;x+=60)line(x,y+h,x+30,y+h);};
sieve(390,170);
text('sieve 1: branches',1000,455,48); text('is the base branch main?  yes, both go on',1000,515,38);
arrow([[900,575],[900,650]]); arrow([[1100,575],[1100,650]]);
sieve(670,230);
text('sieve 2: paths',1000,725,48); lines(['"warehouse/**"','"!warehouse/**/*.md"'],1000,790,40,56,'middle');
highlight(1370,960,560,130);
arrow([[1250,845],[1500,880],[1620,955]],{stroke:BLUE});
text('warehouse/README.md',1650,1020,38); text('caught by the ! line',1650,1070,36,'middle',GREY);
arrow([[960,920],[955,970],[960,1020]]);
rect(640,1040,640,110); text('fct_bookings.sql',960,1110,42);
arrow([[960,1160],[960,1230]]);
text('one file came through, so the workflow starts',960,1300,48);
signature();
