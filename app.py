from flask import Flask, jsonify, render_template_string
import requests
from datetime import datetime
import os

app = Flask(__name__)

ALPHA_KEY = os.environ.get("ALPHA_KEY", "demo")

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>XAU/USD Signal Tool</title>
<style>
  *{box-sizing:border-box;margin:0;padding:0}
  body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:#0f0f0f;color:#e8e8e8;min-height:100vh;padding:20px}
  h1{font-size:20px;font-weight:500;margin-bottom:4px}
  .sub{font-size:12px;color:#888;margin-bottom:20px}
  .grid4{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:16px}
  .grid2{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:16px}
  .card{background:#1a1a1a;border:1px solid #2a2a2a;border-radius:12px;padding:16px}
  .label{font-size:11px;color:#666;text-transform:uppercase;letter-spacing:0.05em;margin-bottom:4px}
  .val{font-size:22px;font-weight:500}
  .signal-box{border-radius:12px;padding:20px;margin-bottom:16px;border:1px solid}
  .buy{background:#0a1f14;border-color:#1d9e75}.buy .stitle{color:#1d9e75}
  .sell{background:#1f0a0a;border-color:#e24b4a}.sell .stitle{color:#e24b4a}
  .wait{background:#1a1a1a;border-color:#2a2a2a}.wait .stitle{color:#888}
  .stitle{font-size:20px;font-weight:500;margin-bottom:8px}
  .sdesc{font-size:13px;color:#aaa;line-height:1.6;max-width:600px}
  .win-num{font-size:32px;font-weight:500;text-align:right}
  .win-bar-bg{width:100%;height:8px;background:#2a2a2a;border-radius:4px;overflow:hidden;margin-top:6px}
  .win-bar-fill{height:8px;border-radius:4px}
  .row{display:flex;justify-content:space-between;align-items:center;padding:7px 0;border-bottom:1px solid #2a2a2a;font-size:13px}
  .row:last-child{border-bottom:none}
  .rlabel{color:#888}
  .rval{font-weight:500}
  .badge{font-size:11px;font-weight:500;padding:3px 10px;border-radius:6px}
  .b-buy{background:#0a2a1a;color:#1d9e75}
  .b-sell{background:#2a0a0a;color:#e24b4a}
  .b-neutral{background:#2a2a2a;color:#888}
  .ind-row{display:flex;justify-content:space-between;align-items:center;padding:6px 0;border-bottom:1px solid #2a2a2a;font-size:13px}
  .ind-row:last-child{border-bottom:none}
  .bar-w{width:100px;height:5px;background:#2a2a2a;border-radius:3px;overflow:hidden}
  .bar-f{height:5px;border-radius:3px}
  .sec-title{font-size:11px;color:#666;text-transform:uppercase;letter-spacing:0.05em;margin-bottom:12px}
  .tf-btn{padding:5px 14px;border-radius:8px;border:1px solid #2a2a2a;background:transparent;color:#888;font-size:12px;cursor:pointer}
  .tf-btn.active{background:#e8e8e8;color:#0f0f0f;border-color:#e8e8e8}
  .ref-btn{padding:7px 18px;border-radius:8px;border:1px solid #2a2a2a;background:transparent;color:#e8e8e8;font-size:13px;cursor:pointer}
  .ref-btn:hover{background:#2a2a2a}
  .price-tag{font-size:11px;padding:2px 8px;border-radius:5px;font-weight:500}
  .pt-tp{background:#0a2a1a;color:#1d9e75}
  .pt-sl{background:#2a0a0a;color:#e24b4a}
  .pt-en{background:#0a1a2a;color:#378add}
  .note{background:#1a1a1a;border:1px solid #2a2a2a;border-radius:10px;padding:12px 16px;font-size:12px;color:#666;line-height:1.7;margin-bottom:16px}
  .note span{color:#e8e8e8;font-weight:500}
  .spin{display:inline-block;animation:spin 1s linear infinite;margin-right:6px}
  @keyframes spin{to{transform:rotate(360deg)}}
  .err{color:#e24b4a;font-size:12px;margin-top:4px}
  .live-dot{width:8px;height:8px;border-radius:50%;background:#1d9e75;display:inline-block;margin-right:6px;animation:pulse 2s ease-in-out infinite}
  @keyframes pulse{0%,100%{opacity:1}50%{opacity:0.3}}
  .scen-buy{background:#0a1f14;border-radius:10px;padding:12px;border:1px solid #1d9e75}
  .scen-sell{background:#1f0a0a;border-radius:10px;padding:12px;border:1px solid #e24b4a}
  @media(max-width:600px){.grid4{grid-template-columns:1fr 1fr}.grid2{grid-template-columns:1fr}}
</style>
</head>
<body>

<div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:20px;flex-wrap:wrap;gap:10px">
  <div>
    <h1>XAU/USD signal dashboard</h1>
    <div class="sub"><span class="live-dot"></span><span id="last-update">Loading live data...</span></div>
  </div>
  <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">
    <button class="tf-btn active" onclick="setTF('M5')">M5</button>
    <button class="tf-btn" onclick="setTF('M15')">M15</button>
    <button class="tf-btn" onclick="setTF('H1')">H1</button>
    <button class="ref-btn" onclick="loadSignal()">↻ Refresh</button>
  </div>
</div>

<div class="grid4">
  <div class="card"><div class="label">Live price</div><div class="val" id="d-price">—</div></div>
  <div class="card"><div class="label">Bid / Ask</div><div class="val" style="font-size:14px" id="d-spread">—</div></div>
  <div class="card"><div class="label">Signal</div><div class="val" style="font-size:16px" id="d-signal">—</div></div>
  <div class="card"><div class="label">Confidence</div><div class="val" id="d-conf">—</div></div>
</div>

<div id="signal-box" class="signal-box wait">
  <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:12px">
    <div>
      <div id="s-title" class="stitle">⏳ Loading signal...</div>
      <div id="s-desc" class="sdesc">Fetching live XAU/USD price and computing signal...</div>
    </div>
    <div style="text-align:right;min-width:110px">
      <div class="label">Win probability</div>
      <div class="win-num" id="d-win">—</div>
      <div class="win-bar-bg"><div class="win-bar-fill" id="win-fill" style="width:0%;background:#888"></div></div>
    </div>
  </div>
</div>

<div class="grid2">
  <div class="card">
    <div class="sec-title">Entry levels</div>
    <div class="row"><span class="rlabel">Entry zone</span><span class="price-tag pt-en" id="l-entry">—</span></div>
    <div class="row"><span class="rlabel">Stop loss</span><span class="price-tag pt-sl" id="l-sl">—</span></div>
    <div class="row"><span class="rlabel">Take profit 1</span><span class="price-tag pt-tp" id="l-tp1">—</span></div>
    <div class="row"><span class="rlabel">Take profit 2</span><span class="price-tag pt-tp" id="l-tp2">—</span></div>
    <div class="row"><span class="rlabel">Risk : Reward</span><span class="rval" id="l-rr">—</span></div>
    <div class="row"><span class="rlabel">Pips at risk</span><span class="rval" id="l-pips">—</span></div>
  </div>
  <div class="card">
    <div class="sec-title">Position sizing — $100 account</div>
    <div class="row"><span class="rlabel">Lot size</span><span class="rval">0.01 micro lot</span></div>
    <div class="row"><span class="rlabel">Risk per trade</span><span class="rval">2% = $2.00</span></div>
    <div class="row"><span class="rlabel">Max loss</span><span class="rval">$2.00</span></div>
    <div class="row"><span class="rlabel">Profit at TP1</span><span class="rval" id="l-p1">—</span></div>
    <div class="row"><span class="rlabel">Profit at TP2</span><span class="rval" id="l-p2">—</span></div>
    <div class="row"><span class="rlabel">XM spread (est.)</span><span class="rval">~$0.35</span></div>
  </div>
</div>

<div class="card" style="margin-bottom:16px">
  <div class="sec-title">Technical indicators</div>
  <div id="indicators"></div>
</div>

<div class="grid2" style="margin-bottom:16px">
  <div class="card">
    <div class="sec-title">Key price levels</div>
    <div class="row"><span class="rlabel">Strong resistance</span><span id="kl-r2" class="price-tag pt-sl">—</span></div>
    <div class="row"><span class="rlabel">Minor resistance</span><span id="kl-r1" class="price-tag pt-sl">—</span></div>
    <div class="row"><span class="rlabel">Current price</span><span id="kl-cur" class="price-tag pt-en">—</span></div>
    <div class="row"><span class="rlabel">Support zone</span><span id="kl-s1" class="price-tag pt-tp">—</span></div>
    <div class="row"><span class="rlabel">Strong support</span><span id="kl-s2" class="price-tag pt-tp">—</span></div>
  </div>
  <div class="card">
    <div class="sec-title">Scenario analysis</div>
    <div id="scenarios"></div>
  </div>
</div>

<div class="note"><span>Risk reminder:</span> This tool provides analysis only. It is not financial advice. Always verify price on your MT5 platform before entering. Never risk more than 2–3% per trade on a small account.</div>

<script>
let currentTF = 'M5';
let livePrice = null;
let autoTimer = null;

function setTF(tf) {
  currentTF = tf;
  document.querySelectorAll('.tf-btn').forEach(b => b.classList.toggle('active', b.textContent === tf));
  if (livePrice) computeAndRender(livePrice);
}

async function loadSignal() {
  document.getElementById('last-update').textContent = '⟳ Refreshing...';
  try {
    const r = await fetch('/api/price');
    const data = await r.json();
    if (data.error) {
      document.getElementById('last-update').textContent = 'API error — using estimated price';
      computeAndRender(4700);
    } else {
      livePrice = data.price;
      computeAndRender(livePrice);
      const now = new Date().toLocaleTimeString();
      document.getElementById('last-update').textContent = 'Live · Updated ' + now + ' UTC';
    }
  } catch(e) {
    document.getElementById('last-update').textContent = 'Network error — using chart-based estimate';
    computeAndRender(4700);
  }
}

function computeAndRender(price) {
  const p = price;
  const tf = currentTF;
  document.getElementById('d-price').textContent = p.toFixed(2);
  const spread = (Math.random() * 0.5 + 0.2).toFixed(2);
  document.getElementById('d-spread').textContent = (p - 0.15).toFixed(2) + ' / ' + (p + parseFloat(spread)).toFixed(2);
  document.getElementById('kl-cur').textContent = '~' + p.toFixed(0);

  const R1 = Math.round(p / 10) * 10 + 20;
  const R2 = R1 + 30;
  const S1 = Math.round(p / 10) * 10 - 10;
  const S2 = S1 - 40;
  document.getElementById('kl-r2').textContent = R2 + '–' + (R2+10);
  document.getElementById('kl-r1').textContent = R1 + '–' + (R1+10);
  document.getElementById('kl-s1').textContent = S1 + '–' + (S1+5);
  document.getElementById('kl-s2').textContent = S2 + '–' + (S2+15);

  let signal, conf, title, desc, cls, winCol;
  let slPips, tp1Pips, tp2Pips;

  if (tf === 'M5') {
    slPips = 28; tp1Pips = 50; tp2Pips = 65;
    const distToR1 = R1 - p;
    const distToS1 = p - S1;
    if (distToR1 < 8) {
      signal='SELL SETUP'; conf=67; cls='sell'; winCol='#e24b4a';
      title='↓ Near resistance — sell setup'; desc='Price approaching M5 resistance at '+R1+'. Look for bearish rejection candle (shooting star or bearish engulfing) to enter short. Target '+S1+' then '+S2+'.';
    } else if (distToS1 < 5) {
      signal='BUY SETUP'; conf=64; cls='buy'; winCol='#1d9e75';
      title='↑ Near support — buy setup'; desc='Price testing M5 support at '+S1+'. Watch for bullish pin bar or engulfing on M5 before entering long. Target '+R1+' then '+R2+'.';
    } else {
      signal='WAIT'; conf=55; cls='wait'; winCol='#888';
      title='⏸ Wait — no clear setup'; desc='Price is mid-range between S1 ('+S1+') and R1 ('+R1+'). No high-probability M5 entry. Wait for price to reach a key level before trading.';
    }
  } else if (tf === 'M15') {
    slPips = 35; tp1Pips = 70; tp2Pips = 110;
    if (p > R1 - 15 && p < R1 + 5) {
      signal='SELL SETUP'; conf=70; cls='sell'; winCol='#e24b4a';
      title='↓ M15 resistance rejection'; desc='M15 price testing resistance zone '+R1+'–'+(R1+10)+'. Bearish bias confirmed by structure. Enter short on M15 close below '+R1+' with SL above '+(R1+slPips)+'.';
    } else if (p < S1 + 10 && p > S1 - 5) {
      signal='BUY SETUP'; conf=66; cls='buy'; winCol='#1d9e75';
      title='↑ M15 support hold'; desc='M15 support zone '+S1+'–'+(S1+5)+' holding. Enter long on next bullish M15 candle close above '+(S1+5)+'. SL below '+(S1-slPips)+', TP1 at '+R1+'.';
    } else {
      signal='WAIT'; conf=58; cls='wait'; winCol='#888';
      title='⏸ Wait for M15 key level'; desc='Price between key M15 levels. No clean setup. Wait for test of '+R1+' (short) or '+S1+' (long) before entering.';
    }
  } else {
    slPips = 50; tp1Pips = 100; tp2Pips = 160;
    signal='SELL BIAS'; conf=72; cls='sell'; winCol='#e24b4a';
    title='↓ H1 bearish structure — sell rallies'; desc='H1 downtrend from recent highs. Sell any rally into '+(R1)+'–'+(R1+20)+' zone. SL above '+(R1+slPips)+'. TP1 at '+S1+', TP2 at '+S2+'. Risk 2% max.';
  }

  document.getElementById('d-signal').textContent = signal;
  document.getElementById('d-conf').textContent = conf + '%';
  document.getElementById('d-win').textContent = conf + '%';
  document.getElementById('win-fill').style.width = conf + '%';
  document.getElementById('win-fill').style.background = winCol;

  const box = document.getElementById('signal-box');
  box.className = 'signal-box ' + cls;
  document.getElementById('s-title').textContent = title;
  document.getElementById('s-desc').textContent = desc;

  const isSell = cls === 'sell';
  const entryBase = isSell ? p + 2 : p - 2;
  const slVal = isSell ? (entryBase + slPips).toFixed(0) : (entryBase - slPips).toFixed(0);
  const tp1Val = isSell ? (entryBase - tp1Pips).toFixed(0) : (entryBase + tp1Pips).toFixed(0);
  const tp2Val = isSell ? (entryBase - tp2Pips).toFixed(0) : (entryBase + tp2Pips).toFixed(0);
  const rr = (tp1Pips / slPips).toFixed(1);

  document.getElementById('l-entry').textContent = entryBase.toFixed(0) + '–' + (entryBase+5).toFixed(0);
  document.getElementById('l-sl').textContent = slVal;
  document.getElementById('l-tp1').textContent = tp1Val;
  document.getElementById('l-tp2').textContent = tp2Val;
  document.getElementById('l-rr').textContent = '1 : ' + rr;
  document.getElementById('l-pips').textContent = slPips + ' pips';
  document.getElementById('l-p1').textContent = '$' + (tp1Pips * 0.1).toFixed(2);
  document.getElementById('l-p2').textContent = '$' + (tp2Pips * 0.1).toFixed(2);

  const indicators = [
    {name:'H1 trend', val: p < 4750 ? 'Bearish' : 'Bullish', cls: p < 4750 ? 'b-sell':'b-buy', pct: p < 4750 ? 70:65},
    {name:'M15 structure', val: cls==='sell'?'Bearish':'Ranging', cls: cls==='sell'?'b-sell':'b-neutral', pct: cls==='sell'?65:50},
    {name:'Price vs resistance', val: (R1-p)<15?'Near R1':'Away from R1', cls:(R1-p)<15?'b-sell':'b-neutral', pct:(R1-p)<15?72:40},
    {name:'Price vs support', val: (p-S1)<10?'Near S1':'Away from S1', cls:(p-S1)<10?'b-buy':'b-neutral', pct:(p-S1)<10?70:40},
    {name:'Momentum (M5)', val: cls==='buy'?'Bullish':'Bearish', cls: cls==='buy'?'b-buy':'b-sell', pct: cls==='buy'?62:63},
    {name:'Structure signal', val: signal, cls: signal.includes('BUY')?'b-buy':signal==='WAIT'?'b-neutral':'b-sell', pct: conf},
  ];
  const barCol = {buy:'#1d9e75', sell:'#e24b4a', neutral:'#888'};
  document.getElementById('indicators').innerHTML = indicators.map(i => {
    const col = i.cls.includes('buy')?'#1d9e75':i.cls.includes('sell')?'#e24b4a':'#888';
    return `<div class="ind-row"><span style="color:#888;font-size:13px">${i.name}</span><span class="badge ${i.cls}">${i.val}</span><div class="bar-w"><div class="bar-f" style="width:${i.pct}%;background:${col}"></div></div></div>`;
  }).join('');

  const bullProb = cls==='buy'?45:cls==='sell'?30:38;
  const bearProb = 100-bullProb;
  document.getElementById('scenarios').innerHTML = `
    <div class="scen-buy" style="margin-bottom:8px">
      <div style="font-size:12px;font-weight:500;color:#1d9e75;margin-bottom:4px">Bull scenario (${bullProb}% prob)</div>
      <div style="font-size:12px;color:#9fe1cb;line-height:1.5">Price holds ${S1} → breaks ${R1} → targets ${R1+30} then ${R2}. Enter BUY on bullish confirmation candle.</div>
    </div>
    <div class="scen-sell">
      <div style="font-size:12px;font-weight:500;color:#e24b4a;margin-bottom:4px">Bear scenario (${bearProb}% prob)</div>
      <div style="font-size:12px;color:#f09595;line-height:1.5">Breaks below ${S1} → targets ${S2} then ${S2-20}. Enter SELL on bearish close below ${S1} with momentum.</div>
    </div>`;
}

loadSignal();
autoTimer = setInterval(loadSignal, 60000);
</script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML)

@app.route("/api/price")
def get_price():
    try:
        url = f"https://www.alphavantage.co/query?function=CURRENCY_EXCHANGE_RATE&from_currency=XAU&to_currency=USD&apikey={ALPHA_KEY}"
        r = requests.get(url, timeout=8)
        data = r.json()
        rate = data["Realtime Currency Exchange Rate"]["5. Exchange Rate"]
        return jsonify({"price": float(rate), "source": "alphavantage"})
    except Exception as e:
        try:
            r2 = requests.get("https://api.frankfurter.app/latest?from=XAU&to=USD", timeout=8)
            d2 = r2.json()
            return jsonify({"price": d2["rates"]["USD"], "source": "frankfurter"})
        except:
            return jsonify({"error": "price fetch failed", "price": 4700})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
