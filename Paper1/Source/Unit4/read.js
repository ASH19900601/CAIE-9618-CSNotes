$('sources').onclick=function(){
  const muted=document.body.classList.toggle('quiet');
  this.textContent=muted?'显示卷号':'隐藏卷号';
};
const bitInput=$('sBits'),places=$('sPlaces'),resultRows=document.querySelectorAll('#shiftdemo .digits');
function showShifts(){
  const value=bitInput.value,n=Number(places.value);
  const ok=/^[01]{8}$/.test(value);
  $('bitsError').hidden=ok;
  bitInput.setAttribute('aria-invalid',String(!ok));
  document.querySelector('.bitread').hidden=!ok;
  $('sExplanation').hidden=!ok;
  $('sCount').textContent=n;
  if(!ok)return;
  const left=value.slice(n),right=value.slice(0,8-n),zero='0'.repeat(n);
  const rows=[value,left+zero,left+zero,left+value.slice(0,n),zero+right,value[0].repeat(n)+right,value.slice(-n)+right];
  resultRows.forEach((row,i)=>{
    [...row.children].forEach((b,j)=>{
      b.textContent=rows[i][j];
      const fill=i>0&&(i<4?j>=8-n:j<n);
      b.className=fill?(i%3===0?'back':'zero'):'';
    });
  });
  const signed=Number.parseInt(value,2)-(value[0]==='1'?256:0);
  const product=signed*2**n;
  const result=(product< -128||product>127)?'溢出，'+product+' 超出 −128 至 127 的范围':'得 '+product;
  $('sExplanation').textContent='原值按补码读为 '+signed+'，算术左移 '+n+' 位'+result+'，算术右移 '+n+' 位得 '+(signed>>n)+'。';
}
bitInput.oninput=places.onchange=showShifts;
$('sReset').onclick=()=>{bitInput.value='11101001';places.value='2';showShifts()};
showShifts();
// Keep the original table headings beside the values when a row wraps on a phone.
for(const table of document.querySelectorAll('.art .cmp.n3, .art .margin')){
  if(table.matches('[id="4.2-B"] .idea+h3+.wrap .n3,[id="4.2-C"] .idea+h3+.wrap .n3'))continue;
  table.classList.add('stack');
  const titles=[...table.tHead.rows[0].cells].map(cell=>cell.textContent);
  for(const row of table.tBodies[0].rows){
    [...row.cells].forEach((cell,i)=>{cell.dataset.column=titles[i]});
  }
}
