const traceRows=[...document.querySelectorAll('.source code')];
const debugStates=[
 [2,10,'—','断点停在第一行之前，Count = 2，Total = 10。'],
 [3,10,'—','第一行执行完毕。Count 加了 1，Total 尚未更新。'],
 [3,13,'—','第二行用更新后的 Count 计算 10 + 3，Total 变成 13。'],
 [3,13,'13','最后一行输出 13。变量值保持不变。']
];
let nextLine=0;
function drawStep(){
  const [count,total,out,desc]=debugStates[nextLine];
  $('countVal').textContent=count;
  $('totalVal').textContent=total;
  $('displayVal').textContent=out;
  $('debugMsg').textContent=desc;
  $('stepBack').disabled=nextLine===0;
  $('stepNext').disabled=nextLine===traceRows.length;
  traceRows.forEach((row,i)=>row.classList.toggle('now',nextLine===i));
}
$('stepNext').onclick=()=>{nextLine++;drawStep()};
$('stepBack').onclick=()=>{nextLine--;drawStep()};
$('stepReset').onclick=()=>{nextLine=0;drawStep()};
drawStep();
