// size: 2000x1150
// out: images/stage5/cache_secrets_artifacts/shelves.png
// Reader gets: a cache is a speed-up that can vanish, an artifact belongs to one run, and a secret reaches only one step.
text('cache: speed-up',80,110,54,'start');
line(80,330,880,330,{strokeWidth:5});
rect(120,190,330,140);text('~/.cache/',285,250,36);text('pre-commit',285,298,36);
text('key: pre-commit-Linux-9b24...',80,400,38,'start');
text('may be empty tomorrow',80,460,42,'start',GREY);
text('artifact: result',1100,110,54,'start');
line(1100,330,1900,330,{strokeWidth:5});
rect(1140,190,360,140);text('stays.duckdb',1320,275,40);
text('run #12, name: warehouse',1100,400,38,'start');
text('kept 90 days by default',1100,460,42,'start',GREY);
rect(180,700,480,280);text('secrets',420,790,52);
rect(385,860,70,60);curve([[395,860],[400,825],[420,815],[440,825],[445,860]]);
text('BOOKING_API_TOKEN',420,962,34);
highlight(1190,720,640,240);
rect(1200,730,620,220);text('one step',1510,805,48);
lines(['env:','  BOOKING_API_TOKEN:','    ${{ secrets... }}'],1240,850,34,42);
arrow([[660,840],[930,830],[1195,840]],{stroke:BLUE});
text('only this step sees it',930,790,40,'middle',BLUE);
signature();
