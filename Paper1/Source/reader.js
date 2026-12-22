const $=id=>document.getElementById(id);
if($('grays'))$('grays').onclick=function(){
  const off=document.body.classList.toggle('nogray');
  this.textContent=off?'显示灰色备选':'隐藏灰色备选';
};
if($('search')){
  const norm=s=>s.toLowerCase().replace(/[.·()（）\s\-_/]/g,'');
  const records=[...document.querySelectorAll('.task')].map(el=>({
    el,words:norm(el.dataset.tags+' '+el.textContent),
    paper:el.dataset.stems.split(' ').map(norm),num:norm(el.dataset.question)
  }));
  const groups=[...document.querySelectorAll('details.family')];
  const sections=[...document.querySelectorAll('.topiclist,.exercise')];
  const controls=[...document.querySelectorAll('.tools input,.tools select')];
  const filters=['codes','units','kinds'].filter(k=>$(k));
  function apply(){
    let n=0;
    const query=$('search').value.toLowerCase().trim().replace(/([sw]\d\d[-·/]?1[123])(?=q\d)/g,'$1 ').replace(/\b(group|order)\s+by\b/g,'$1by');
    const terms=query?query.split(/\s+/):[];
    const filtered=controls.some(c=>c.value);
    const tests=terms.map(raw=>{
      let t=norm(raw);
      if(/^[sw]\d{2}(1[123])?$/.test(t))return x=>x.paper.some(p=>p.startsWith(t));
      if(/^q?\d{1,2}[a-z]?(i{1,3}|iv|v|vi)?$/.test(t)&&!raw.includes('.')){
        t=t.replace(/^q/,'');
        return x=>x.num===t||(/^\d+[a-z]?$/.test(t)&&x.num.startsWith(t)&&!/^\d/.test(x.num.slice(t.length)));
      }
      return x=>x.words.includes(t);
    });
    for(const x of records){
      const show=tests.every(test=>test(x))&&filters.every(k=>!$(k).value||$(k).value===x.el.dataset[k.slice(0,-1)]);
      x.el.hidden=!show;
      if(show)n++;
    }
    $('nmatch').textContent=n+' 题';
    for(const group of groups){
      group.hidden=!group.querySelector('.task:not([hidden])');
      group.open=filtered&&!group.hidden;
      group.querySelector('summary span').hidden=!!filtered;
    }
    for(const section of sections)section.hidden=!!filtered&&!section.querySelector('.task:not([hidden])');
    for(const c of document.querySelectorAll('.cross'))c.hidden=!!filtered;
    if($('families'))$('families').textContent=filtered?'收起题组':'展开题组';
  }
  for(const el of controls)el.addEventListener('input',apply);
  $('reset').onclick=()=>{
    for(const c of controls)c.value='';
    apply();
    for(const x of records)x.el.querySelector('details').open=false;
    $('answers').textContent='展开评分提示';
  };
  $('answers').onclick=function(){
    const open=this.textContent.startsWith('展开');
    document.querySelectorAll('.task:not([hidden]) details').forEach(d=>d.open=open);
    if(open&&$('families')){
      groups.filter(g=>!g.hidden).forEach(g=>g.open=true);
      $('families').textContent='收起题组';
    }
    this.textContent=open?'收起评分提示':'展开评分提示';
  };
  if($('families'))$('families').onclick=function(){
    const open=this.textContent.startsWith('展开');
    groups.filter(g=>!g.hidden).forEach(g=>g.open=open);
    this.textContent=open?'收起题组':'展开题组';
  };
  function visit(){
    const id=location.hash.slice(1),target=$(id);
    if(!target||!id.match(/^(q\d|qo\d|pU|t\d)/))return;
    if(target.hidden||target.closest('[hidden]')||(!id.startsWith('q')&&controls.some(c=>c.value)))$('reset').click();
    if(id.startsWith('q')){
      const family=target.closest('details.family');
      if(family)family.open=true;
      target.querySelector('details').open=true;
    }
    if(id.startsWith('pU'))target.querySelectorAll('details.family').forEach(d=>d.open=true);
    target.scrollIntoView();
  }
  apply();window.addEventListener('hashchange',visit);visit();
  document.addEventListener('click',event=>{
    const a=event.target.closest('a[href^="#"]');
    if(a&&a.hash===location.hash)requestAnimationFrame(visit);
  });
}
for(const lab of document.querySelectorAll('.trail')){
  const slider=lab.querySelector('input');
  const prev=lab.querySelector('.prev'),next=lab.querySelector('.next'),all=lab.querySelector('.all');
  const steps=[...lab.querySelectorAll('li')];
  function draw(){
    const i=slider.valueAsNumber-1;
    const full=lab.classList.contains('whole');
    lab.querySelector('output').textContent=(i+1)+' / '+steps.length;
    prev.disabled=i===0;next.disabled=i===steps.length-1;
    steps.forEach((step,j)=>{step.hidden=!full&&i!==j;step.classList.toggle('current',i===j)});
    all.textContent=full?'单步看':'看全过程';
  }
  slider.oninput=draw;
  prev.onclick=()=>{slider.stepDown();draw()};
  next.onclick=()=>{slider.stepUp();draw()};
  all.onclick=()=>{lab.classList.toggle('whole');draw()};
  draw();
}
