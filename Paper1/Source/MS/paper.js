const $=id=>document.getElementById(id);
$('grays').onclick=function(){this.textContent=document.body.classList.toggle('nogray')?'显示备选':'隐藏备选'};
$('tags').onclick=function(){this.textContent=document.body.classList.toggle('notags')?'全部标签':'精简标签'};
