// size: 2000x1400
// out: images/stage4/workflow_anatomy/nested_boxes.png
// Reader gets: a workflow holds triggers and jobs, a job holds steps, and the empty runner fills up one step at a time.
text('.github/workflows/ci.yml',60,90,48,'start');
rect(50,120,1035,1190);
text('the workflow file',1060,180,38,'end',GREY);
rect(100,200,760,110); text('on: pull_request',130,270,44,'start'); 
text('the event',830,270,36,'end',GREY);
rect(100,350,940,920); text('jobs:',130,415,44,'start');
rect(150,450,870,780); text('check:',180,520,44,'start'); text('one job',990,520,36,'end',GREY);
text('runs-on: ubuntu-latest',220,590,40,'start');
text('steps:',220,665,40,'start');
const steps=['1. actions/checkout@v7','2. astral-sh/setup-uv@v10.4.2','3. uv sync --locked','4. uv run ruff check .','5. uv run pytest'];
highlight(235,700,560,76);
steps.forEach((s,i)=>{rect(240,700+i*100,740,76,{strokeWidth:2.4});text(s,265,752+i*100,38,'start');});
text('the runner: a new machine',1560,210,46);
const state=[['starts empty'],['your repo'],['your repo','+ uv'],['your repo','+ uv','+ locked packages']];
const tops=[270,470,690,960], hs=[130,150,190,250];
state.forEach((a,i)=>{rect(1340,tops[i],500,hs[i]);lines(a,1590,tops[i]+80-(a.length>2?15:0),40,56,'middle');});
['before step 1','after step 1','after step 2','after step 3'].forEach((s,i)=>text(s,1325,tops[i]+70,34,'end',GREY));
arrow([[1590,405],[1592,460]]); arrow([[1590,625],[1592,680]]); arrow([[1590,885],[1592,950]],{stroke:BLUE});
signature();
