const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
const css=`*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;font-family:Inter;color:#fff;position:relative;background:transparent}.c{position:absolute;left:0;right:0;text-align:center}`;
const ph=r=>`<svg width="84" height="84" viewBox="0 0 24 24" fill="#fff" style="transform:rotate(${r}deg)"><path d="M6.6 10.8c1.4 2.8 3.8 5.1 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1C10.600 21 3 13.400 3 4c0-.6.4-1 1-1h3.500c.6 0 1 .4 1 1 0 1.200.2 2.400.6 3.600.1.3 0 .7-.2 1z"/></svg>`;
const S={text:`<div class=c style="top:235px;font-size:44px;font-weight:500;opacity:.8">Kiruvchi qoʻngʻiroq</div><div class=c style="top:310px;font-size:118px;font-weight:700;letter-spacing:-3px">Doktor</div><div class=c style="top:462px;font-size:44px;font-weight:500;opacity:.85">Habibullo Shams klinikasi</div>
<div class=c style="top:1712px;left:120px;right:auto;width:300px;font-size:38px;font-weight:500">Rad etish</div><div class=c style="top:1712px;right:120px;left:auto;width:300px;font-size:38px;font-weight:500">Javob berish</div>`,
red:`<div style="position:absolute;left:175px;top:1495px;width:190px;height:190px;border-radius:50%;background:#e5383b;display:grid;place-items:center">${ph(135)}</div>`,
green:`<div style="position:absolute;left:715px;top:1495px;width:190px;height:190px;border-radius:50%;background:#2fbf57;display:grid;place-items:center">${ph(0)}</div>`,
holo:`<div style="position:absolute;left:70px;top:150px;right:70px;font-size:40px;font-weight:600;letter-spacing:5px;color:#aef0ff;text-shadow:0 0 18px #27b9ff">SHIFOKOR YUKLANMOQDA</div>`,
holo2:`<div style="position:absolute;left:70px;top:150px;right:70px;font-size:40px;font-weight:600;letter-spacing:5px;color:#c9ffe0;text-shadow:0 0 18px #2be08a">SHIFOKOR TAYYOR</div>`,
rlab:`<div style="position:absolute;left:78px;top:300px;font-size:92px;font-weight:700;color:#dff1ff;opacity:.9">R</div>`};
for(const k in S){await p.setContent(`<style>${css}</style>${S[k]}`);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:`ui_${k}.png`,omitBackground:true})}
await b.close()})()
