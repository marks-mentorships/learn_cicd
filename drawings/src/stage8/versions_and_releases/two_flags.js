// size: 2000x1100
// out: images/stage8/versions_and_releases/two_flags.png
// Reader gets: a tag is a flag on one commit of main, and pushing it starts the release workflow.
highlight(850,150,330,110);
line(80,520,1160,520);
text('main',80,590,48,'start');
[150,320,490,660,830,1000].forEach(x=>ell(x,520,54,54,{fill:'#fff',fillStyle:'solid'}));
const flag=(x,v)=>{line(x,493,x,180);rect(x,180,250,90);text(v,x+125,242,48);};
flag(320,'v1.2.1');flag(890,'v1.3.0');
text('a tag stays on its commit',320,660,40,'middle',GREY);
text('main moves on',1000,660,40,'middle',GREY);
arrow([[1150,225],[1310,250],[1420,390]],{stroke:BLUE});
text('git push origin v1.3.0',1310,180,40,'start',BLUE);
rect(1230,400,540,240);
text('release.yml',1500,470,48);
lines(['tag = version?','uv run pytest','gh release create'],1270,525,38,46);
arrow([[1500,650],[1490,710],[1500,765]]);
rect(1230,780,540,200);
text('release v1.3.0',1500,850,48);
text('notes written by GitHub',1500,925,38,'middle',GREY);
signature();
