/* Admin editing layer: text overrides, added blocks, admin bar. Loaded by the site and the deck. */
(function(){
"use strict";
var API="https://zwhjmqyizqhycoqdhhay.supabase.co/rest/v1/rpc/",KEY="sb_publishable_wxgJNaPL5Va_qyb5ht1HeA_WEsOP3u8";
var S={scope:"site",pass:null,admin:null,on:false,texts:{},blocks:[],bv:0,ready:false},orig=new WeakMap(),bar=null,pop=null,hov=null,bypass=false;
var SKIP="script,style,noscript,textarea,select,option,input,dialog,[data-sx],.tbl,#gate";
var CSS=
"[data-sx-ui]{font-family:inherit;box-sizing:border-box}[data-sx-ui] *{box-sizing:border-box}"+
"#sx-bar{position:fixed;left:50%;bottom:14px;transform:translateX(-50%);z-index:9000;display:flex;flex-wrap:wrap;gap:6px;align-items:center;justify-content:center;background:#13322B;color:#fff;padding:8px 10px 8px 16px;border-radius:14px;box-shadow:0 10px 34px rgba(0,0,0,.35);max-width:94vw;font-size:13.5px;font-weight:700}"+
"#sx-bar span{opacity:.75;margin-right:4px;letter-spacing:.08em;text-transform:uppercase;font-size:11px}"+
"#sx-bar button{height:34px;padding:0 12px;border-radius:9px;border:1.5px solid rgba(255,255,255,.28);background:transparent;color:#fff;font:inherit;cursor:pointer;white-space:nowrap}"+
"#sx-bar button:hover{background:rgba(255,255,255,.14)}#sx-bar button.on{background:#C5E86C;border-color:#C5E86C;color:#13322B}"+
"html.sx-on body{cursor:text}.sx-h{outline:2px dashed #00AB8E!important;outline-offset:3px;border-radius:3px}"+
"#sx-pop{position:fixed;z-index:9100;width:min(440px,94vw);background:#fff;color:#3A3E3F;border-radius:14px;box-shadow:0 18px 60px rgba(19,50,43,.4);padding:16px;font-size:14px;line-height:1.45;text-align:left;cursor:default}"+
"#sx-pop h4{margin:0 0 8px;font-size:15px;color:#006751;font-weight:800}"+
"#sx-pop textarea,#sx-pop input{width:100%;border:1.5px solid #CBD5D1;border-radius:9px;padding:9px 11px;font:inherit;color:inherit;background:#fff;margin:0 0 8px;display:block}"+
"#sx-pop textarea{min-height:92px;resize:vertical}#sx-pop textarea:focus,#sx-pop input:focus{outline:0;border-color:#006751}"+
"#sx-pop label{display:block;font-size:12px;font-weight:700;color:#6B7374;margin:0 0 3px}"+
"#sx-pop p{margin:0 0 8px;font-size:12.5px;color:#6B7374}#sx-pop p.err{color:#B3261E;font-weight:700;min-height:0}"+
"#sx-pop .row{display:flex;flex-wrap:wrap;gap:6px;align-items:center}"+
"#sx-pop button{height:36px;padding:0 13px;border-radius:9px;border:1.5px solid #006751;background:#fff;color:#006751;font:inherit;font-weight:700;cursor:pointer}"+
"#sx-pop button.go{background:#006751;color:#fff}#sx-pop button.link{border:0;padding:0 4px;text-decoration:underline;margin-left:auto}#sx-pop button:disabled{opacity:.5}"+
"#sx-pop .seg{display:flex;gap:6px;margin:0 0 8px}#sx-pop .seg button.on{background:#E6F4EF}"+
"#sx-flash{position:fixed;left:50%;top:14px;transform:translateX(-50%);z-index:9200;background:#006751;color:#fff;padding:10px 16px;border-radius:10px;font-weight:700;font-size:14px;box-shadow:0 8px 30px rgba(0,0,0,.3);max-width:92vw}"+
".sx-blocks{display:grid;gap:12px;margin:0 0 18px}.sx-blocks[data-place=bottom]{margin:22px 0 0}"+
".sx-block{background:#fff;border:1px solid #DFE6E3;border-left:5px solid #00AB8E;border-radius:12px;padding:16px 18px;color:#3A3E3F}"+
".sx-block h3{margin:0 0 6px;font-size:18px;color:#006751}.sx-block p{margin:0 0 8px;line-height:1.55}.sx-block ul{margin:0 0 8px;padding-left:20px}.sx-block li{margin:0 0 4px;line-height:1.5}.sx-block>:last-child{margin-bottom:0}"+
".sx-block a{color:#006751;font-weight:700;word-break:break-word}"+
".sx-block .tools2{display:flex;gap:6px;margin-top:10px}.sx-block .tools2 button{height:30px;padding:0 11px;border-radius:8px;border:1.5px solid #006751;background:#fff;color:#006751;font:inherit;font-size:12.5px;font-weight:700;cursor:pointer}"+
"html.sx-admin .toast{bottom:76px}html.sx-admin body{padding-bottom:64px}"+
"@media(max-width:640px){#sx-bar{left:8px;right:8px;transform:none;max-width:none;padding:8px}#sx-bar span{display:none}#sx-bar button{flex:1 1 auto;padding:0 8px;font-size:12.5px}html.sx-admin .toast{bottom:112px}html.sx-admin body{padding-bottom:100px}}"+
"@media print{#sx-bar,#sx-pop,#sx-flash{display:none!important}}";

function h(tag,attrs,kids){var e=document.createElement(tag);for(var k in attrs||{}){if(k==="text")e.textContent=attrs[k];else if(k==="cls")e.className=attrs[k];else e.setAttribute(k,attrs[k])}(kids||[]).forEach(function(c){e.appendChild(c)});return e}
async function call(fn,body){
  var r;try{r=await fetch(API+fn,{method:"POST",headers:{"Content-Type":"application/json",apikey:KEY},body:JSON.stringify(body||{})})}catch(e){throw new Error("No connection. Nothing was saved. Try again.")}
  var j=null;try{j=await r.json()}catch(e){}
  if(!r.ok)throw new Error(j&&j.message?j.message:"That could not be saved. Try again in a minute.");
  return j}
function rpc(fn,body){body=body||{};body.p_admin=S.admin;return call(fn,body)}
function sess(v){try{if(v===undefined)return sessionStorage.getItem("sx-admin");if(v===null)sessionStorage.removeItem("sx-admin");else sessionStorage.setItem("sx-admin",v)}catch(e){return null}}
function flash(t){var o=document.getElementById("sx-flash");if(o)o.remove();var d=h("div",{id:"sx-flash","data-sx":"","data-sx-ui":"",role:"status",text:t});document.body.appendChild(d);setTimeout(function(){d.remove()},3200)}

/* ---------- text overrides ---------- */
function norm(s){return String(s).replace(/\s+/g," ").trim()}
function eligible(n){
  if(!n||n.nodeType!==3)return false;var p=n.parentElement;if(!p||p.closest(SKIP))return false;
  return /[A-Za-z\u00C0-\u024F]{2}/.test(orig.get(n)||n.nodeValue)}
function proc(n){
  if(!eligible(n))return;
  var k=orig.get(n);if(k==null){k=norm(n.nodeValue);if(!k)return;orig.set(n,k)}
  var t=S.texts[k],want=t!=null?t:k;
  if(norm(n.nodeValue)!==norm(want)){var m=n.nodeValue.match(/^(\s*)[\s\S]*?(\s*)$/);n.nodeValue=(m[1]?" ":"")+want+(m[2]?" ":"")}}
function walk(root){
  if(!root)return;if(root.nodeType===3){proc(root);return}
  if(root.nodeType!==1)return;
  var w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT),n,a=[];while((n=w.nextNode()))a.push(n);a.forEach(proc)}
function nodesOf(k){var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT),n,a=[];while((n=w.nextNode()))if(orig.get(n)===k)a.push(n);return a}
function relayout(){try{window.dispatchEvent(new Event("resize"))}catch(e){}}
var obs=new MutationObserver(function(recs){
  recs.forEach(function(r){
    if(r.type==="characterData"){var n=r.target,k=orig.get(n);
      if(k!=null){var want=S.texts[k]!=null?norm(S.texts[k]):k;if(norm(n.nodeValue)===want)return;orig.delete(n)}
      proc(n)}
    else [].forEach.call(r.addedNodes,walk)});
  blocks()});

/* ---------- added blocks ---------- */
function hosts(){return S.scope==="site"?[].slice.call(document.querySelectorAll("#s-program .bsec,#s-guests,#s-pipeline,#s-decks")):[]}
function curHost(){var s=document.querySelector("section.on");if(!s)return null;if(s.id==="s-program")return s.querySelector(".bsec.on")||null;return s}
function hostName(x){var b=x&&document.querySelector('.jump button[data-j="'+x.id+'"]'),t=x&&document.getElementById("t-"+x.id.replace(/^s-/,""));return norm((b||t||{textContent:"this page"}).textContent)}
function bodyNodes(txt){
  var out=[],ul=null;
  String(txt||"").split(/\n/).forEach(function(line){
    var l=line.trim();if(!l){ul=null;return}
    var li=/^[-*\u2022]\s+/.test(l),e=h(li?"li":"p");
    (li?l.replace(/^[-*\u2022]\s+/,""):l).split(/(https?:\/\/[^\s]+)/).forEach(function(part,i){
      if(i%2){var u=part.replace(/[.,;:)]+$/,"");e.appendChild(h("a",{href:u,target:"_blank",rel:"noopener",text:u}));if(u!==part)e.appendChild(document.createTextNode(part.slice(u.length)))}
      else if(part)e.appendChild(document.createTextNode(part))});
    if(li){if(!ul){ul=h("ul");out.push(ul)}ul.appendChild(e)}else{ul=null;out.push(e)}});
  return out}
function blocks(){
  if(!S.ready)return;
  hosts().forEach(function(host){["top","bottom"].forEach(function(place){
    var list=S.blocks.filter(function(b){return b.tab===host.id&&b.place===place}),c=null;
    [].forEach.call(host.children,function(x){if(x.classList.contains("sx-blocks")&&x.dataset.place===place)c=x});
    if(!c&&!list.length)return;
    var ver=S.bv+"|"+(S.admin?1:0);
    if(c&&c.dataset.v===ver)return;
    if(!c){c=h("div",{cls:"sx-blocks","data-sx":"","data-place":place});
      if(place==="bottom")host.appendChild(c);
      else{var f=host.firstElementChild;if(f&&(f.classList.contains("headrow")||/^H[1-3]$/.test(f.tagName)))host.insertBefore(c,f.nextSibling);else host.insertBefore(c,host.firstChild)}}
    c.dataset.v=ver;c.textContent="";c.style.display=list.length?"":"none";
    list.forEach(function(b){
      var d=h("div",{cls:"sx-block"});if(b.title)d.appendChild(h("h3",{text:b.title}));bodyNodes(b.body).forEach(function(n){d.appendChild(n)});
      if(S.admin)d.appendChild(h("div",{cls:"tools2","data-sx-ui":""},[h("button",{type:"button","data-sxb":"edit","data-id":b.id,text:"Edit block"}),h("button",{type:"button","data-sxb":"del","data-id":b.id,text:"Delete"})]));
      c.appendChild(d)})})})}
function reblock(){S.bv++;blocks()}

/* ---------- popovers ---------- */
function closePop(){if(pop){pop.remove();pop=null}}
function openPop(x,y,build){
  closePop();pop=h("div",{id:"sx-pop","data-sx":"","data-sx-ui":"",role:"dialog"});build(pop);document.body.appendChild(pop);
  ["keydown","keyup","keypress"].forEach(function(t){pop.addEventListener(t,function(e){e.stopPropagation();if(t==="keydown"&&e.key==="Escape")closePop()})});
  var w=pop.offsetWidth,ht=pop.offsetHeight,vw=window.innerWidth,vh=window.innerHeight;
  if(x==null){x=(vw-w)/2;y=Math.max(12,(vh-ht)/2-40)}
  pop.style.left=Math.max(8,Math.min(x,vw-w-8))+"px";pop.style.top=Math.max(8,Math.min(y+14,vh-ht-8))+"px";
  var f=pop.querySelector("textarea,input");if(f){f.focus();if(f.select&&f.tagName==="INPUT")f.select()}}
function busy(p,on){[].forEach.call(p.querySelectorAll("button"),function(b){b.disabled=on})}

function openText(n,e,ctl){
  var k=orig.get(n),cur=S.texts[k]!=null?S.texts[k]:k,count=nodesOf(k).length;
  openPop(e.clientX,e.clientY,function(p){
    var ta=h("textarea",{maxlength:"4000","aria-label":"Text"});ta.value=cur;
    var err=h("p",{cls:"err",role:"alert"}),save=h("button",{type:"button",cls:"go",text:"Save"}),cancel=h("button",{type:"button",text:"Cancel"}),row=h("div",{cls:"row"},[save,cancel]);
    p.appendChild(h("h4",{text:"Edit text"}));p.appendChild(ta);
    if(count>1)p.appendChild(h("p",{text:"This exact text appears "+count+" times on this page. All of them change."}));
    p.appendChild(err);
    async function put(v){busy(p,true);err.textContent="";
      try{var r=await rpc("summit_text_set",{p_scope:S.scope,p_orig:k,p_txt:v});if(r&&r.txt!=null)S.texts[k]=r.txt;else delete S.texts[k];
        nodesOf(k).forEach(proc);closePop();relayout();flash(r&&r.txt!=null?"Saved. Live for everyone now.":"Back to the original text.")}
      catch(x){err.textContent=x.message;busy(p,false)}}
    save.addEventListener("click",function(){var v=norm(ta.value);if(!v){err.textContent="Text cannot be empty. Use Restore original to undo an edit.";return}put(v)});
    cancel.addEventListener("click",closePop);
    ta.addEventListener("keydown",function(ev){if(ev.key==="Enter"&&(ev.metaKey||ev.ctrlKey))save.click()});
    if(S.texts[k]!=null){var rs=h("button",{type:"button",text:"Restore original"});rs.addEventListener("click",function(){put("")});row.appendChild(rs)}
    if(ctl){var go=h("button",{type:"button",cls:"link",text:"Open this instead"});go.addEventListener("click",function(){closePop();bypass=true;try{ctl.click()}finally{bypass=false}});row.appendChild(go)}
    p.appendChild(row)})}

function openBlock(b){
  var host=b?document.getElementById(b.tab):curHost();
  if(!host){flash("Open the page where the block should go first.");return}
  var place=b?b.place:"top";
  openPop(null,null,function(p){
    var ti=h("input",{type:"text",maxlength:"200",id:"sx-bt"}),ta=h("textarea",{maxlength:"8000",id:"sx-bb"}),err=h("p",{cls:"err",role:"alert"}),
        top=h("button",{type:"button",text:"Top of the page"}),bot=h("button",{type:"button",text:"Bottom of the page"}),
        save=h("button",{type:"button",cls:"go",text:b?"Save":"Add"}),cancel=h("button",{type:"button",text:"Cancel"});
    if(b){ti.value=b.title;ta.value=b.body}
    function seg(){top.className=place==="top"?"on":"";bot.className=place==="bottom"?"on":""}
    top.addEventListener("click",function(){place="top";seg()});bot.addEventListener("click",function(){place="bottom";seg()});seg();
    p.appendChild(h("h4",{text:(b?"Edit block on ":"Add a block to ")+hostName(host)}));
    p.appendChild(h("label",{"for":"sx-bt",text:"Title"}));p.appendChild(ti);
    p.appendChild(h("label",{"for":"sx-bb",text:"Text"}));p.appendChild(ta);
    p.appendChild(h("p",{text:"Leave an empty line between paragraphs. Start a line with a dash for a bullet. Links become clickable."}));
    p.appendChild(h("div",{cls:"seg"},[top,bot]));p.appendChild(err);p.appendChild(h("div",{cls:"row"},[save,cancel]));
    cancel.addEventListener("click",closePop);
    save.addEventListener("click",async function(){busy(p,true);err.textContent="";
      try{var r=await rpc("summit_block_save",{p_id:b?b.id:null,p_tab:host.id,p_place:place,p_title:ti.value,p_body:ta.value});
        S.blocks=S.blocks.filter(function(x){return x.id!==r.id});S.blocks.push(r);reblock();closePop();flash("Saved. Live for everyone now.")}
      catch(x){err.textContent=x.message;busy(p,false)}})})}
function delBlock(b,btn){
  if(btn.dataset.sure!=="1"){btn.dataset.sure="1";btn.textContent="Delete for good?";setTimeout(function(){btn.dataset.sure="";btn.textContent="Delete"},4000);return}
  btn.disabled=true;rpc("summit_block_del",{p_id:b.id}).then(function(){S.blocks=S.blocks.filter(function(x){return x.id!==b.id});reblock();flash("Block deleted.")},function(x){btn.disabled=false;flash(x.message)})}

function openLogin(){
  if(S.admin){flash("You are already signed in as admin.");return}
  openPop(null,null,function(p){
    var pw=h("input",{type:"password",autocomplete:"current-password","aria-label":"Admin password"}),err=h("p",{cls:"err",role:"alert"}),go=h("button",{type:"button",cls:"go",text:"Sign in"}),cancel=h("button",{type:"button",text:"Cancel"});
    p.appendChild(h("h4",{text:"Admin sign-in"}));p.appendChild(pw);p.appendChild(err);p.appendChild(h("div",{cls:"row"},[go,cancel]));
    cancel.addEventListener("click",closePop);
    async function tryIt(){var v=pw.value;if(!v)return;busy(p,true);err.textContent="";
      try{await call("summit_admin_check",{p_admin:v});closePop();signIn(v);flash("Signed in. Turn on Edit text, then click any text.")}catch(x){err.textContent=x.message;busy(p,false)}}
    go.addEventListener("click",tryIt);pw.addEventListener("keydown",function(e){if(e.key==="Enter")tryIt()})})}
function openPass(){
  openPop(null,null,function(p){
    var a=h("input",{type:"password",autocomplete:"new-password",id:"sx-p1"}),b=h("input",{type:"password",autocomplete:"new-password",id:"sx-p2"}),err=h("p",{cls:"err",role:"alert"}),go=h("button",{type:"button",cls:"go",text:"Change password"}),cancel=h("button",{type:"button",text:"Cancel"});
    p.appendChild(h("h4",{text:"Change the admin password"}));p.appendChild(h("label",{"for":"sx-p1",text:"New password (12 characters or more)"}));p.appendChild(a);
    p.appendChild(h("label",{"for":"sx-p2",text:"Repeat it"}));p.appendChild(b);p.appendChild(err);p.appendChild(h("div",{cls:"row"},[go,cancel]));
    cancel.addEventListener("click",closePop);
    go.addEventListener("click",async function(){
      if(a.value.length<12){err.textContent="Use at least 12 characters.";return}if(a.value!==b.value){err.textContent="The two entries do not match.";return}
      busy(p,true);try{await rpc("summit_admin_setpass",{p_new:a.value});S.admin=a.value;sess(a.value);closePop();flash("Password changed.")}catch(x){err.textContent=x.message;busy(p,false)}})})}

/* ---------- admin bar and edit mode ---------- */
function setOn(v){S.on=v;document.documentElement.classList.toggle("sx-on",v);if(hov){hov.classList.remove("sx-h");hov=null}if(bar)drawBar();if(!v)closePop()}
function drawBar(){
  bar.textContent="";bar.appendChild(h("span",{text:"Admin"}));
  var e=h("button",{type:"button","data-sxa":"edit",cls:S.on?"on":"",text:S.on?"Edit text: on":"Edit text: off"});bar.appendChild(e);
  if(S.scope==="site")bar.appendChild(h("button",{type:"button","data-sxa":"block",text:"Add a block"}));
  bar.appendChild(h("button",{type:"button","data-sxa":"pass",text:"Password"}));bar.appendChild(h("button",{type:"button","data-sxa":"out",text:"Sign out"}))}
function signIn(v){S.admin=v;sess(v);if(!bar){bar=h("div",{id:"sx-bar","data-sx":"","data-sx-ui":""});document.body.appendChild(bar);
    bar.addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;var a=b.dataset.sxa;
      if(a==="edit")setOn(!S.on);else if(a==="block")openBlock(null);else if(a==="pass")openPass();else if(a==="out")signOut()})}
  document.documentElement.classList.add("sx-admin");drawBar();reblock();document.dispatchEvent(new CustomEvent("sx-admin"))}
function signOut(){setOn(false);S.admin=null;sess(null);document.documentElement.classList.remove("sx-admin");if(bar){bar.remove();bar=null}reblock();document.dispatchEvent(new CustomEvent("sx-admin"))}
function nodeAt(e){
  var n=null,t=e.target;if(!t||t.nodeType!==1)return null;
  try{if(document.caretRangeFromPoint){var r=document.caretRangeFromPoint(e.clientX,e.clientY);n=r&&r.startContainer}
      else if(document.caretPositionFromPoint){var c=document.caretPositionFromPoint(e.clientX,e.clientY);n=c&&c.offsetNode}}catch(x){}
  if(n&&n.nodeType===3&&t.contains(n)&&eligible(n)&&orig.get(n)!=null)return n;
  for(var i=0;i<t.childNodes.length;i++){var c2=t.childNodes[i];if(eligible(c2)&&orig.get(c2)!=null)return c2}
  return null}
document.addEventListener("click",function(e){
  var bb=e.target.closest&&e.target.closest("button[data-sxb]");
  if(bb&&S.admin){var b=S.blocks.filter(function(x){return x.id===bb.dataset.id})[0];if(b){if(bb.dataset.sxb==="edit")openBlock(b);else delBlock(b,bb)}return}
  if(!S.on||bypass||!e.target.closest||e.target.closest("[data-sx-ui]"))return;
  var n=nodeAt(e);if(!n){if(pop)closePop();return}
  e.preventDefault();e.stopPropagation();e.stopImmediatePropagation();
  openText(n,e,e.target.closest("button,a,summary,[role=tab],tr.r,[data-j],[data-t]"))},true);
document.addEventListener("mouseover",function(e){
  if(!S.on)return;var t=e.target;if(hov){hov.classList.remove("sx-h");hov=null}
  if(!t||t.nodeType!==1||t.closest("[data-sx-ui]"))return;
  for(var i=0;i<t.childNodes.length;i++)if(eligible(t.childNodes[i])){hov=t;t.classList.add("sx-h");return}},true);

async function init(o){
  o=o||{};S.scope=o.scope||"site";S.pass=o.pass||null;
  if(!document.getElementById("sx-css")){var st=h("style",{id:"sx-css"});st.textContent=CSS;document.head.appendChild(st)}
  var c=o.content;
  if(!c){try{c=S.scope==="deck"?{texts:await call("summit_deck_texts",{})}:await call("summit_content",{p_pass:S.pass})}catch(e){c=null}}
  S.texts=(c&&c.texts)||{};S.blocks=(c&&c.blocks)||[];S.ready=true;
  walk(document.body);obs.observe(document.body,{childList:true,subtree:true,characterData:true});reblock();relayout();
  var v=sess();if(v){try{await call("summit_admin_check",{p_admin:v});signIn(v)}catch(e){sess(null)}}
  if(o.login&&!S.admin)openLogin()}
window.SX={init:init,login:openLogin,rpc:rpc,flash:flash,isAdmin:function(){return !!S.admin}};
})();
