// size: 2000x1100
// out: images/stage0/stays_tour/lab_copy.png
// Reader gets: you edit one file in exercises, and cicd-lab copies it into a full repo in playground.
text('you edit this',370,330,46);
rect(60,370,620,260);
text('exercises/stage4/',370,470,42);
text('first_workflow.yml',370,540,42);
highlight(1205,785,210,70);
const bodyY=frame(1010,100,930,840,'editor','playground/first_workflow/');
lines(['stays/','tests/','scripts/','warehouse/','pyproject.toml','.github/','    workflows/','        ci.yml'],
  1080,bodyY+100,44,80);
arrow([[690,500],[830,560],[940,760],[1060,815],[1190,818]],{stroke:BLUE});
text('uv run cicd-lab first_workflow',520,760,42,'middle',BLUE);
text('the copy is built again every time',520,850,38,'middle',GREY);
signature();
