// size: 2000x900
// out: images/stage1/lint_python/ruff_message.png
// Reader gets: each part of one ruff line says where the problem is and what it is.
text('one ruff message, part by part',1000,110,48);
const y=470;
// [code text, x centre, label, where the label sits]
highlight(900,y-60,190,86);
const part=(s,cx,label,up)=>{text(s,cx,y,46);
  const ly=up?250:700; lines(label,cx,up?ly:ly,38,50,'middle',GREY);
  arrow(up?[[cx,ly+75],[cx,y-70]]:[[cx,ly-55],[cx,y+40]]);};
part('stays/extra.py',260,['file'],true);
text(':',450,y,46);
part('1',490,['line'],false);
text(':',535,y,46);
part('8',580,['column'],true);
text(':',625,y,46);
part('F401',995,['rule code','F = Pyflakes family'],true);
part('[*]',1180,['--fix can','repair it'],false);
part('`os` imported but unused',1600,['reason'],true);
signature();
