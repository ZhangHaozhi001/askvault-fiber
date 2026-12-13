const fs=require('fs'),vm=require('vm');
const h=fs.readFileSync(__dirname+'/hosted/index.html','utf8');
let js=h.match(/<script>([\s\S]*)<\/script>/)[1];
const els={};
function el(id){return els[id]||(els[id]={id,value:'',textContent:'',innerHTML:'',style:{}})}
el('asker').value='fan-01';el('price').value='3';el('deadline').value='30';
el('question').value='Why is my channel stuck?';el('visibility').value='private';el('viewAs').value='asker';
const ctx={document:{getElementById:el,querySelectorAll:()=>[]},alert:m=>{throw new Error('alert '+m)},setInterval:()=>0,console,Date,Math};
js+=';globalThis.__x={get qs(){return qs},get askerBal(){return askerBal},get expertBal(){return expertBal},get platformBal(){return platformBal},get notes(){return notes},get answeredCount(){return answeredCount}}';vm.createContext(ctx);vm.runInContext(js,ctx);Object.defineProperty(ctx,'qs',{get:()=>ctx.__x.qs});['askerBal','expertBal','platformBal','notes','answeredCount'].forEach(k=>Object.defineProperty(ctx,k,{get:()=>ctx.__x[k]}));
const assert=(n,c)=>{console.log((c?'PASS':'FAIL')+' '+n);if(!c)process.exitCode=1};
// judge path: ask -> pay -> answer (private, fee split)
ctx.ask();let q=ctx.qs[ctx.qs.length-1];
assert('ask creates open private q',q.state==='open'&&q.visibility==='private'&&q.fee===0.09);
ctx.pay(q.id);assert('pay held + locked + available drops',q.state==='held'&&el('lockAsker').textContent.includes('3')&&el('balAsker').textContent.includes('193'));
el('a-'+q.id).value='Check TLC expiry and peer connection.';
ctx.answer(q.id);
assert('answered Paid',q.state==='answered'&&q.invoice==='Paid');
assert('fee split 97/3',Math.abs(ctx.expertBal-(4+2.91))<1e-9&&Math.abs(ctx.platformBal-0.09)<1e-9&&ctx.askerBal===193);
assert('notifications both sides',ctx.notes.some(n=>n.who==='asker')&&ctx.notes.some(n=>n.who==='expert'));
// public view masks private answer
el('viewAs').value='public';ctx.render();
assert('private masked for public',el('list').innerHTML.includes('Private answer')&&!el('list').innerHTML.includes('Check TLC expiry'));
el('viewAs').value='asker';ctx.render();
assert('asker sees answer',el('list').innerHTML.includes('Check TLC expiry'));
// refund path free
el('visibility').value='public';el('deadline').value='30';ctx.ask();let q2=ctx.qs[ctx.qs.length-1];
ctx.pay(q2.id);q2.deadline=Date.now()-1;ctx.tick();
assert('deadline auto-refund no fee',q2.state==='refunded'&&ctx.platformBal===0.09&&ctx.askerBal===193);
assert('expert count 1 (sample not counted)',ctx.answeredCount===1);
console.log('judge-path done');
