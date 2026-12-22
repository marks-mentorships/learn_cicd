// size: 2000x1250
// out: images/stage8/protect_main/castle.png
// Reader gets: main sits behind four rules, and a pull request gets in only with an approval and a green ci-ok.
highlight(1150,520,620,560);
// castle wall with battlements
rect(1000,330,920,750);
for(let i=0;i<6;i++)rect(1000+i*168,260,80,70);
text('main',1460,450,90);
// gate with four locks
rect(1150,520,620,560);
['deletion','non_fast_forward','pull_request','required_status_checks'].forEach((s,i)=>{
  const y=590+i*130;
  rect(1190,y,60,48);curve([[1202,y],[1205,y-28],[1220,y-36],[1235,y-28],[1238,y]]);
  text(s,1275,y+38,38,'start');});
// pull request with two keys
rect(80,520,520,420);
text('pull request',340,590,56);
const key=(y,s)=>{ell(150,y,56,56);line(178,y,270,y);line(245,y,245,y+24);line(270,y,270,y+30);text(s,300,y+12,40,'start');};
key(700,'1 approval');key(830,'green ci-ok');
arrow([[620,730],[880,715],[1130,730]],{stroke:BLUE});
text('both keys open it',800,680,42,'middle',BLUE);
text('a red ci-ok stays outside',340,1020,40,'middle',GREY);
signature();
