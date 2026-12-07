/* QR Shield: app logic (camera scan, image decode, scam analysis, report rendering) */
(function(){
  var $=function(id){return document.getElementById(id)};
  var video=$('video'),canvas=$('canvas'),ctx=canvas.getContext('2d',{willReadFrequently:true});
  var stream=null,raf=null,history=[];

  // theme
  $('theme').onclick=function(){var r=document.documentElement,dark=r.dataset.theme?r.dataset.theme==='dark':matchMedia('(prefers-color-scheme:dark)').matches;r.dataset.theme=dark?'light':'dark';try{localStorage.setItem('qrshield-theme',r.dataset.theme)}catch(e){}};

  function setStatus(t){$('status').textContent=t}
  function needLib(){if(typeof jsQR==='undefined'){setStatus('The QR reader library did not load. Check your internet connection, then refresh the page.');return true}return false}
  window.addEventListener('error',function(e){setStatus('Something went wrong: '+(e.message||'unknown error'))});
  function esc(s){return String(s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}

  // camera
  var facing='environment',torchOn=false;
  $('start').onclick=function(){
    if(needLib())return;
    if(!window.isSecureContext){setStatus('The camera needs HTTPS or localhost. Upload an image instead, or run the site from a local server.');return}
    if(!navigator.mediaDevices||!navigator.mediaDevices.getUserMedia){setStatus('Camera is not available here. Upload an image instead.');return}
    navigator.mediaDevices.getUserMedia({video:{facingMode:{ideal:facing}}}).then(function(s){
      stream=s;video.srcObject=s;video.style.display='block';video.play();
      $('idle').style.display='none';$('vp').classList.add('scanning');
      $('start').hidden=true;$('stop').hidden=false;$('switchCam').hidden=false;setupTorch();setStatus('Scanning… hold the code inside the frame.');
      raf=requestAnimationFrame(tick);
    }).catch(function(e){
      setStatus(e&&e.name==='NotAllowedError'?'Camera permission was blocked. Allow camera access or upload an image.':'Could not start the camera. Upload an image instead.');
    });
  };
  function stopCam(){
    if(raf)cancelAnimationFrame(raf);raf=null;
    if(stream){stream.getTracks().forEach(function(t){t.stop()});stream=null}
    video.srcObject=null;$('idle').style.display='';$('vp').classList.remove('scanning');
    canvas.style.display='none';video.style.display='';
    $('start').hidden=false;$('stop').hidden=true;$('switchCam').hidden=true;$('torch').hidden=true;torchOn=false;$('torch').textContent='Torch';
  }
  $('stop').onclick=function(){stopCam();setStatus('Camera stopped.')};
  function tick(){
    if(video.readyState===video.HAVE_ENOUGH_DATA){
      canvas.width=video.videoWidth;canvas.height=video.videoHeight;
      ctx.drawImage(video,0,0);
      var img=ctx.getImageData(0,0,canvas.width,canvas.height);
      var code=jsQR(img.data,img.width,img.height,{inversionAttempts:'dontInvert'});
      if(code&&code.data){stopCam();handle(code.data);return}
    }
    raf=requestAnimationFrame(tick);
  }

  $('switchCam').onclick=function(){facing=facing==='environment'?'user':'environment';stopCam();$('start').onclick()};
  function setupTorch(){var t=stream&&stream.getVideoTracks()[0],c=t&&t.getCapabilities?t.getCapabilities():{};$('torch').hidden=!c.torch}
  $('torch').onclick=function(){var t=stream&&stream.getVideoTracks()[0];if(!t)return;torchOn=!torchOn;
    t.applyConstraints({advanced:[{torch:torchOn}]}).catch(function(){setStatus('Torch is not supported on this camera.')});
    $('torch').textContent=torchOn?'Torch off':'Torch'};

  // upload
  $('upload').onclick=function(){$('file').click()};
  $('file').onchange=function(e){decodeFile(e.target.files[0]);e.target.value=''};
  function decodeFile(f){
    if(!f||needLib())return;
    var im=new Image(),url=URL.createObjectURL(f);
    im.onload=function(){
      var max=1400,sc=Math.min(1,max/Math.max(im.width,im.height));
      canvas.width=Math.round(im.width*sc);canvas.height=Math.round(im.height*sc);
      ctx.drawImage(im,0,0,canvas.width,canvas.height);
      var d=ctx.getImageData(0,0,canvas.width,canvas.height);
      var code=jsQR(d.data,d.width,d.height,{inversionAttempts:'attemptBoth'});
      URL.revokeObjectURL(url);
      if(code&&code.data)handle(code.data);else setStatus('No QR code found in that image. Try a sharper, closer photo.');
    };
    im.onerror=function(){setStatus('That file could not be read as an image.')};
    im.src=url;
  }
  // drag & drop and paste an image
  var vp=$('vp');
  ['dragenter','dragover'].forEach(function(ev){vp.addEventListener(ev,function(e){e.preventDefault();vp.classList.add('drag')})});
  ['dragleave','drop'].forEach(function(ev){vp.addEventListener(ev,function(){vp.classList.remove('drag')})});
  vp.addEventListener('drop',function(e){e.preventDefault();decodeFile(e.dataTransfer.files[0])});
  document.addEventListener('paste',function(e){var it=(e.clipboardData||{}).items||[];
    for(var i=0;i<it.length;i++){if(it[i].type.indexOf('image')===0){e.preventDefault();decodeFile(it[i].getAsFile());return}}});


  // manual
  $('check').onclick=function(){var v=$('manual').value.trim();if(v)handle(v);else setStatus('Enter a link or text to check.')};
  $('manual').onkeydown=function(e){if(e.key==='Enter')$('check').click()};

  // analysis
  var SHORT=['bit.ly','tinyurl.com','t.co','goo.gl','ow.ly','is.gd','cutt.ly','rb.gy','shorturl.at','tiny.cc','buff.ly','rebrand.ly'];
  var BADTLD=['zip','mov','xyz','top','click','tk','ml','ga','cf','gq','icu','cyou','buzz','rest','country','loan','work','support'];
  var KEYWORDS=['login','signin','verify','verification','secure','account','update','wallet','claim','prize','winner','reward','gift','free','bonus','suspend','unlock','confirm','otp','password','refund','airdrop','recovery','seed'];
  var BRANDS={paypal:['paypal.com'],gcash:['gcash.com'],maya:['maya.ph','paymaya.com'],bdo:['bdo.com.ph'],bpi:['bpi.com.ph'],metrobank:['metrobank.com.ph'],unionbank:['unionbank.com'],amazon:['amazon.com'],apple:['apple.com'],microsoft:['microsoft.com'],google:['google.com'],facebook:['facebook.com'],instagram:['instagram.com'],netflix:['netflix.com'],lazada:['lazada.com','lazada.com.ph'],shopee:['shopee.ph','shopee.com'],lbc:['lbcexpress.com'],dhl:['dhl.com'],fedex:['fedex.com'],binance:['binance.com'],metamask:['metamask.io'],coinbase:['coinbase.com']};
  function regDomain(h){var p=h.split('.');if(p.length<=2)return h;var l2=['com','co','org','net','gov','edu'].indexOf(p[p.length-2])>-1&&p[p.length-1].length===2;return p.slice(l2?-3:-2).join('.')}

  function analyze(raw){
    var checks=[],score=0,info=null,type='Text';
    function add(st,t,d,pts){checks.push({st:st,t:t,d:d});score+=pts||0}
    var text=raw.trim(),u=null;
    var m=text.match(/^([a-z][a-z0-9+.-]*):/i),scheme=m?m[1].toLowerCase():'';
    if(/^https?:$/.test(scheme+':')){try{u=new URL(text);type='Website link'}catch(e){}}
    else if(!scheme&&/^[\w-]+(\.[\w-]+)+(\/\S*)?$/.test(text)){try{u=new URL('http://'+text);type='Website link (no protocol)';add('warn','No protocol given','The link has no https:// prefix, so the connection type is unknown.',8)}catch(e){}}
    if(u){
      var host=u.hostname.toLowerCase(),full=text.toLowerCase();
      info={Type:type,Host:host,Path:(u.pathname+u.search)||'/',Protocol:u.protocol.replace(':','')};
      if(u.protocol==='https:')add('pass','Encrypted connection','The link uses HTTPS.',0);
      else if(u.protocol==='http:'&&type==='Website link')add('fail','Not encrypted','The link uses plain HTTP, so data can be intercepted.',20);
      if(/^\d{1,3}(\.\d{1,3}){3}$/.test(host)||/^\[.*\]$/.test(host))add('fail','Raw IP address','Legitimate services rarely use a bare IP address as a link.',35);
      if(u.username||u.password||/@/.test(text.split('?')[0].replace(/^https?:\/\//i,'').split('/')[0]))add('fail','Hidden login credentials in link','An @ in the address can disguise the real destination.',35);
      if(host.indexOf('xn--')>-1||/[^\x00-\x7f]/.test(text))add('fail','Look-alike characters','The domain uses international characters often used to imitate real brands.',30);
      var sh=SHORT.indexOf(regDomain(host))>-1;
      if(sh)add('warn','Shortened link','The real destination is hidden behind a link shortener.',25);
      var tld=host.split('.').pop();
      if(BADTLD.indexOf(tld)>-1)add('warn','Risky domain ending','.'+tld+' domains are heavily used for throwaway scam sites.',18);
      var subs=host.split('.').length-2;
      if(subs>=3)add('warn','Many subdomains','The address stacks '+subs+' subdomains, a common way to hide the real domain.',15);
      var hy=(host.match(/-/g)||[]).length;
      if(hy>=3)add('warn','Many hyphens in domain','Domains with several hyphens are common in imitation sites.',12);
      var kw=KEYWORDS.filter(function(k){return full.indexOf(k)>-1});
      if(kw.length)add('warn','Pressure or account keywords','Found: '+kw.slice(0,5).join(', ')+'. Scams often use these to rush you.',Math.min(24,8*kw.length));
      var rd=regDomain(host),impersonated=null;
      Object.keys(BRANDS).forEach(function(b){
        if(host.indexOf(b)>-1&&BRANDS[b].indexOf(rd)===-1&&!impersonated)impersonated=b;
      });
      if(impersonated)add('fail','Possible brand impersonation','The address mentions “'+impersonated+'” but does not belong to its official domain.',45);
      if(/\.(apk|exe|msi|scr|bat|dmg|jar)(\?|$)/i.test(u.pathname))add('fail','Direct file download','The link downloads a program file, which can install malware.',40);
      if(text.length>200)add('warn','Unusually long link','Very long links can hide the true destination.',8);
      if(!checks.some(function(c){return c.st!=='pass'}))add('pass','No red flags found','None of the common scam patterns were detected.',0);
      else if(!checks.some(function(c){return c.st==='fail'}))add('pass','No critical red flags','Nothing severe was detected, but review the warnings above.',0);
    } else if(scheme==='wifi'){type='Wi-Fi network';info={Type:type};add('warn','Joins a Wi-Fi network','Only connect to networks you recognise.',12)}
    else if(scheme==='tel'||scheme==='sms'||scheme==='smsto'){type=scheme==='tel'?'Phone call':'Text message';info={Type:type,Target:text.replace(/^[a-z]+:/i,'').split('?')[0]};add('warn','Starts a call or message','Scam codes can trigger premium-rate calls or texts.',22)}
    else if(scheme==='mailto'){type='Email';info={Type:type,To:text.slice(7).split('?')[0]};add('warn','Opens an email draft','Check the recipient before sending anything.',10)}
    else if(/^(bitcoin|ethereum|litecoin|monero|solana):/i.test(text)){type='Crypto payment';info={Type:type};add('fail','Cryptocurrency payment request','Crypto payments cannot be reversed. Verify the recipient first.',45)}
    else if(/^(BEGIN:VCARD|MECARD:)/i.test(text)){type='Contact card';info={Type:type};add('pass','Contact card','Review details before saving.',0)}
    else if(scheme&&scheme!=='http'&&scheme!=='https'){type='Custom app link';info={Type:type,Scheme:scheme+':'};add('warn','Opens another app','Unknown app links can trigger unwanted actions.',25)}
    else{info={Type:type,Length:text.length+' characters'};add('pass','Plain text','This code holds text only and cannot open anything by itself.',0);
      if(/(otp|password|pin|seed|recovery)/i.test(text))add('warn','Sensitive words','The text mentions credentials. Never share those.',15)}
    score=Math.min(100,score);
    var v=score>=50?'bad':score>=20?'warn':'ok';
    return {raw:text,info:info,checks:checks,score:score,v:v};
  }

  var V={ok:{h:'Valid and looks safe',p:'No scam indicators were found in this QR code.',tag:'Valid',c:'var(--ok)',ic:'<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>'},
         warn:{h:'Suspicious: proceed with care',p:'Some warning signs were detected. Verify the source first.',tag:'Suspicious',c:'var(--warn)',ic:'<path d="M12 3L2 20h20z"/><path d="M12 10v5M12 18v.01"/>'},
         bad:{h:'Likely scam: do not open',p:'Multiple serious red flags were found. Do not enter details or pay.',tag:'Scam',c:'var(--bad)',ic:'<circle cx="12" cy="12" r="9"/><path d="M8 8l8 8M16 8l-8 8"/>'}};

  function reportText(r){
    return ['QR Shield report','Verdict: '+V[r.v].tag+' ('+r.score+'/100)','Content: '+r.raw,'']
      .concat(r.checks.map(function(c){return '['+c.st.toUpperCase()+'] '+c.t+': '+c.d}))
      .concat(['','Scanned: '+new Date().toLocaleString(),'Automated estimate, not a guarantee of safety.']).join('\n')}
  function feedback(){
    try{if(navigator.vibrate)navigator.vibrate(120)}catch(e){}
    try{var A=window.AudioContext||window.webkitAudioContext,a=new A(),o=a.createOscillator(),g=a.createGain();
      o.frequency.value=880;g.gain.value=.08;o.connect(g);g.connect(a.destination);o.start();o.stop(a.currentTime+.12)}catch(e){}}

  function render(r){
    var d=V[r.v],i='';
    Object.keys(r.info||{}).forEach(function(k){i+='<dt>'+esc(k)+'</dt><dd>'+esc(r.info[k])+'</dd>'});
    var c=r.checks.map(function(x){return '<li><span class="dot '+x.st+'">'+(x.st==='pass'?'✓':x.st==='fail'?'×':'!')+'</span><div>'+esc(x.t)+'<small>'+esc(x.d)+'</small></div></li>'}).join('');
    $('report').innerHTML=
      '<div class="verdict '+r.v+'" role="alert"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'+d.ic+'</svg><div><h3>'+d.h+'</h3><p>'+d.p+'</p></div></div>'+
      '<div class="meter-label"><span>Risk score</span><strong class="mono" style="color:'+d.c+'">'+r.score+' / 100</strong></div><div class="meter"><b id="mb" style="background:'+d.c+'"></b></div>'+
      '<div class="content-box mono">'+esc(r.raw)+'</div>'+
      '<dl>'+i+'</dl><h2>What we checked</h2><ul class="checks">'+c+'</ul>'+
      '<div class="actions"><button class="btn" id="copy">Copy content</button><button class="btn" id="dl">Download report</button><button class="btn" id="share">Share</button>'+(r.v!=='bad'&&/^https?:/i.test(r.raw)?'<button class="btn primary" id="open">'+(r.v==='ok'?'Open link':'Open anyway')+'</button>':'')+'</div>'+
      '<p class="note">This is an automated heuristic check. It cannot confirm a site is safe, so stay alert for requests for money or personal details.</p>';
    requestAnimationFrame(function(){var b=$('mb');if(b)b.style.width=Math.max(3,r.score)+'%'});
    $('copy').onclick=function(){var t=r.raw;
      (navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){setStatus('Copied to clipboard.')},function(){setStatus('Copy is blocked here. Select the text above to copy it.')})};
    $('dl').onclick=function(){var b=new Blob([reportText(r)],{type:'text/plain'}),a=document.createElement('a');
      a.href=URL.createObjectURL(b);a.download='qr-shield-report.txt';document.body.appendChild(a);a.click();a.remove();
      setTimeout(function(){URL.revokeObjectURL(a.href)},500);setStatus('Report downloaded.')};
    $('share').onclick=function(){var t=reportText(r);
      if(navigator.share)navigator.share({title:'QR Shield report',text:t}).catch(function(){});
      else if(navigator.clipboard)navigator.clipboard.writeText(t).then(function(){setStatus('Report copied to clipboard.')},function(){setStatus('Sharing is not available here.')});
      else setStatus('Sharing is not available here.')};
    if($('open'))$('open').onclick=function(){
      if(r.v==='warn'&&!confirm('This link has warning signs. Open it anyway?'))return;
      window.open(r.raw,'_blank','noopener,noreferrer')};
  }

  function renderHistory(){
    if(!history.length)return;
    $('history').innerHTML=history.map(function(h,ix){return '<li tabindex="0" data-i="'+ix+'"><span class="tag '+h.v+'">'+V[h.v].tag+'</span><span class="t mono">'+esc(h.raw)+'</span></li>'}).join('');
    Array.prototype.forEach.call($('history').children,function(li){
      var go=function(){var h=history[+li.dataset.i];render(h)};
      li.onclick=go;li.onkeydown=function(e){if(e.key==='Enter')go()};
    });
  }

  // session stats tiles
  var counts={total:0,ok:0,warn:0,bad:0};
  function showCounts(){$('statTotal').textContent=counts.total;$('statOk').textContent=counts.ok;
    $('statWarn').textContent=counts.warn;$('statBad').textContent=counts.bad}
  function bump(v){counts.total++;counts[v]++;showCounts()}

  function handle(data){
    feedback();var r=analyze(data);render(r);bump(r.v);
    history=history.filter(function(h){return h.raw!==r.raw});history.unshift(r);history=history.slice(0,8);
    renderHistory();save();
    setStatus('QR code read. See the report.');
    $('report').scrollIntoView({behavior:'smooth',block:'nearest'});
  }

  // clear history and counters
  $('clearHist').onclick=function(){history=[];counts={total:0,ok:0,warn:0,bad:0};showCounts();
    $('history').innerHTML='<li style="cursor:default;color:var(--muted)">Nothing scanned yet.</li>';save();setStatus('History cleared.')};

  // persistence (history, counters, theme)
  var KEY='qrshield-v1';
  function save(){try{localStorage.setItem(KEY,JSON.stringify({raws:history.map(function(h){return h.raw}),counts:counts}))}catch(e){}}
  (function init(){try{
    var t=localStorage.getItem('qrshield-theme');if(t)document.documentElement.dataset.theme=t;
    var s=JSON.parse(localStorage.getItem(KEY)||'null');
    if(s&&s.raws){history=s.raws.map(analyze);counts=s.counts;showCounts();renderHistory()}
  }catch(e){}})();
})();
