// size: 2000x950
// out: images/stage2/hook_basics/hook_gate.png
// Reader gets: the hook is a gate between git commit and the new commit; a failure sends you back to staging.
highlight(770,190,460,110);
rect(70,300,520,240); text('staging area',330,390,50); text('stays/wave.py',330,470,42,'middle',GREY);
text('git commit',330,260,46);
rect(770,180,460,480); text('pre-commit hook',1000,260,48);
rect(830,340,340,110); text('ruff',1000,412,46);
rect(830,490,340,110); text('sqlfluff',1000,562,46);
rect(1420,300,500,240); text('new commit',1670,390,50); text('0700251 Add wave',1670,470,40,'middle',GREY);
arrow([[600,400],[685,396],[755,400]]);
arrow([[1245,400],[1330,396],[1405,400]]); text('passes',1325,370,40);
arrow([[870,670],[650,780],[340,560]],{stroke:BLUE});
text('a check fails: no commit',660,830,44,'middle',BLUE);
text('fix the file, git add, commit again',660,895,40);
signature();
