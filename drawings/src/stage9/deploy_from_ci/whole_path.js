// size: 2000x900
// out: images/stage9/deploy_from_ci/whole_path.png
// Reader gets: the whole path from a commit to the live release, and which file controls each step.
text('from An\'s commit to what readers see',1000,100,52);
const xs=[40,370,700,1030,1360,1690];
const step=(i,a,b,f1,f2)=>{const x=xs[i];rect(x,300,270,190);text(a,x+135,385,42);text(b,x+135,445,36,'middle',GREY);
  line(x+135,500,x+135,590,{strokeWidth:2});text(f1,x+135,650,34);if(f2)text(f2,x+135,700,34);};
highlight(1020,290,290,210);
step(0,'git commit','hooks run','.pre-commit-','config.yaml');
step(1,'pull request','checks run','ci.yml:','lint, test, dbt');
step(2,'ci-ok','one gate','ci.yml +','branch rule');
step(3,'merge','into main','deploy.yml','starts');
step(4,'deploy','build, test','deploy.sh,','smoke_test.py');
step(5,'live','readers','current','-> 1.4.0');
for(let i=0;i<5;i++)arrow([[xs[i]+278,395],[xs[i]+300,393],[xs[i]+322,395]]);
text('a red step stops the change before readers see it',1000,810,42);
signature();
