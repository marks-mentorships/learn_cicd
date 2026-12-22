// size: 2000x1150
// out: images/stage2/hook_repos/rev_to_tag.png
// Reader gets: each rev in the config names one tag of that project, written the way the project writes it.
frame(60,60,900,1000,'editor','.pre-commit-config.yaml');
const block=(y,url,rev,id)=>{lines(['- repo: '+url,'  rev: '+rev,'  hooks:','    - id: '+id],100,y,36,56);};
text('repos:',100,200,38,'start');
block(280,'.../pre-commit-hooks','v6.0.0','check-yaml');
block(560,'.../ruff-pre-commit','v0.17.8','ruff-check');
highlight(130,862,330,62);
block(840,'.../sqlfluff','4.6.1','sqlfluff-lint');
const tags=(y,name,list,pick)=>{text('tags of '+name,1620,y-20,40);rect(1400,y,440,190);
  list.forEach((t,i)=>text(t,1620,y+55+i*55,40,'middle',i===pick?INK:GREY));};
tags(180,'pre-commit-hooks',['v5.0.0','v6.0.0','main is a branch'],1);
tags(500,'ruff-pre-commit',['v0.17.8','v0.14.0','main is a branch'],0);
tags(830,'sqlfluff',['4.6.1','4.6.0','main is a branch'],0);
arrow([[390,325],[900,300],[1520,290]]);
arrow([[420,605],[900,560],[1520,550]]);
arrow([[390,885],[900,880],[1520,880]],{stroke:BLUE});
text('no v here',1180,940,44,'middle',BLUE);
signature();
