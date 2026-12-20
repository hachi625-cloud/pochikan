// ---------- 状態 ----------
const S = {
  book: null, bookIdx: 0, mode: null, order: 'seq', unit: '',
  queue: [], pos: 0, score: 0, wrong: [], isWrongRun: false,
};
const $ = id => document.getElementById(id);
const screens = { home:$('scr-home'), mode:$('scr-mode'), quiz:$('scr-quiz'), end:$('scr-end') };
function show(name){
  Object.values(screens).forEach(s=>s.classList.remove('active'));
  screens[name].classList.add('active');
  window.scrollTo(0,0);
}
function shuffle(a){ a=a.slice(); for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]];} return a; }

// ---------- 進捗の保存（localStorage）----------
const SAVE_PREFIX = 'pochitto:v1:';
function saveKey(){
  return SAVE_PREFIX + [S.bookIdx, S.mode, S.unit || 'ALL', S.order].join('|');
}
function saveProgress(){
  if(S.isWrongRun || !S.mode) return;          // まちがい再挑戦は保存しない
  if(S.pos >= S.queue.length) { clearProgress(); return; } // 完了したら消す
  try{
    localStorage.setItem(saveKey(), JSON.stringify({
      order: S.queue.map(it => it.k + '' + it.y), // 出題順を文字で保存
      pos: S.pos, score: S.score,
      wrong: S.wrong.map(it => it.k + '' + it.y),
      total: S.queue.length, at: Date.now(),
    }));
  }catch(e){}
}
function clearProgress(){ try{ localStorage.removeItem(saveKey()); }catch(e){} }
function loadProgress(){
  try{ const raw = localStorage.getItem(saveKey()); return raw ? JSON.parse(raw) : null; }catch(e){ return null; }
}
function findItem(book, key){
  const [k,y] = key.split('');
  return book.items.find(it => it.k===k && it.y===y);
}

// ---------- ホーム ----------
const grid = $('grade-grid');
BOOKS.forEach((b,bi)=>{
  const btn = document.createElement('button');
  btn.className = 'grade-btn';
  btn.innerHTML = `<div class="grade-num">${b.num}<span style="font-size:18px">年</span></div>
    <div class="grade-vol">${b.vol || '上・下'}</div>
    <div class="grade-count">${b.items.length}字</div>`;
  btn.addEventListener('click', ()=>{
    S.book = b; S.bookIdx = bi;
    $('mode-grade-title').textContent = `光村図書 ${b.num}年生${b.vol ? ' ' + b.vol : ''}`;
    buildUnitSelect(b);
    S.mode = null; S.order = 'seq'; S.unit = '';
    document.querySelectorAll('#order-seg button').forEach(x=>x.classList.toggle('on', x.dataset.order==='seq'));
    refreshModeUI();
    show('mode');
  });
  grid.appendChild(btn);
});

function buildUnitSelect(b){
  const sel = $('unit-select');
  const units = [...new Set(b.items.map(it=>it.u))];
  sel.innerHTML = `<option value="">すべての たんげん（${b.items.length}字）</option>` +
    units.map(u=>{
      const n = b.items.filter(it=>it.u===u).length;
      return `<option value="${u.replace(/"/g,'&quot;')}">${u}（${n}字）</option>`;
    }).join('');
  S.unit = '';
}

// ---------- モード選択 ----------
document.querySelectorAll('.mode-card').forEach(c=>{
  c.addEventListener('click', ()=>{ S.mode = c.dataset.mode; refreshModeUI(); });
});
$('order-seg').addEventListener('click', e=>{
  const b = e.target.closest('button'); if(!b) return;
  S.order = b.dataset.order;
  document.querySelectorAll('#order-seg button').forEach(x=>x.classList.toggle('on', x===b));
  refreshModeUI();
});
$('unit-select').addEventListener('change', e=>{ S.unit = e.target.value; refreshModeUI(); });
document.querySelectorAll('[data-back]').forEach(b=>{
  b.addEventListener('click', ()=>{
    if(b.dataset.back === 'mode') saveProgress(); // やめる時に保存
    show(b.dataset.back);
    if(b.dataset.back === 'mode') refreshModeUI();
  });
});

// 現在えらんでいる範囲の問題プール（順番どおり）
function currentPool(){
  return S.book.items.filter(it => !S.unit || it.u === S.unit);
}

// モード選択画面の表示更新（選択状態・開始チップ・つづきから）
function refreshModeUI(){
  $('mc-kanji').classList.toggle('selected', S.mode==='kanji');
  $('mc-hira').classList.toggle('selected', S.mode==='hira');
  const chips = $('start-chips'), resumeBox = $('resume-box');
  if(!S.mode){ chips.innerHTML = '<div class="start-hint">↑ まず クイズの しゅるいを えらんでね</div>'; resumeBox.hidden = true; return; }

  const total = currentPool().length;
  let html = `<button class="start-chip all" data-from="0">さいしょから<span class="sub">1〜${total}</span></button>`;
  if(S.order === 'seq'){
    for(let from=10; from<total; from+=10){
      html += `<button class="start-chip" data-from="${from}">${from+1}問目から<span class="sub">〜${total}</span></button>`;
    }
  }
  chips.innerHTML = html;
  chips.querySelectorAll('.start-chip').forEach(ch=>{
    ch.addEventListener('click', ()=> startQuiz(null, parseInt(ch.dataset.from)));
  });

  // つづきから
  const sv = loadProgress();
  if(sv && sv.pos > 0 && sv.pos < sv.total){
    resumeBox.hidden = false;
    $('resume-info').innerHTML = `まえの つづき：<b>${sv.pos+1}問目</b>（${sv.total}問ちゅう）`;
  } else {
    resumeBox.hidden = true;
  }
}

$('btn-resume').addEventListener('click', ()=>{
  const sv = loadProgress(); if(!sv) return;
  const q = sv.order.map(key => findItem(S.book, key)).filter(Boolean);
  if(!q.length) return;
  S.queue = q; S.pos = Math.min(sv.pos, q.length-1); S.score = sv.score || 0;
  S.wrong = (sv.wrong || []).map(key => findItem(S.book, key)).filter(Boolean);
  S.isWrongRun = false;
  screens.quiz.classList.toggle('mode-kanji', S.mode==='kanji');
  screens.quiz.classList.toggle('mode-hira', S.mode==='hira');
  show('quiz'); renderQ();
});

// ---------- クイズ進行 ----------
function startQuiz(items, fromIndex){
  if(items){
    // まちがいだけ再挑戦
    S.queue = shuffle(items); S.isWrongRun = true;
  } else {
    let pool = currentPool();
    if(!pool.length) pool = S.book.items;
    let q = (S.order === 'shuffle') ? shuffle(pool) : pool.slice();
    if(fromIndex && S.order === 'seq') q = q.slice(fromIndex); // 任意の位置から
    S.queue = q; S.isWrongRun = false;
    clearProgress(); // 新しく始めるので前回の途中保存は消す
  }
  S.pos = 0; S.score = 0; S.wrong = [];
  screens.quiz.classList.toggle('mode-kanji', S.mode==='kanji');
  screens.quiz.classList.toggle('mode-hira', S.mode==='hira');
  show('quiz');
  renderQ();
}

// その漢字の「よみ」をすべて集めた集合（表示よみ y を「・」で分割＋代表よみ＋送りがな形）
function readingSet(it){
  const s = new Set();
  (it.y || '').split(/[・･]/).forEach(x => { x = x.trim(); if(x) s.add(x); });
  if(it.r) s.add(it.r);
  if(it.kp) s.add((it.kp + (it.op || '')).trim());
  return s;
}
function shareReading(a, b){
  const rb = readingSet(b);
  for(const x of readingSet(a)) if(rb.has(x)) return true;
  return false;
}

// 選択肢に出すよみは先頭の3つまで（読みが多い漢字だけ答えが長く見えて当てやすくなるのを防ぐ）。
// 答え合わせの画面では、すべてのよみを出す。
function shortY(y){ return (y || '').split(/[・･]/).slice(0, 3).join('・'); }

function makeChoices(item){
  const pool = S.book.items;
  // 2つのダミーを選ぶ。fnStrict で足りなければ fnLoose で補う。
  // 同じ見た目（ラベル）のダミーが2つ並ばないように、keyFn が同じものは重複させない。
  function pick(fnStrict, fnLoose, keyFn){
    const take = (list, o) => {
      for(const k of shuffle(list)){
        if(o.length >= 2) break;
        if(!o.some(x => keyFn(x) === keyFn(k))) o.push(k);
      }
      return o;
    };
    let o = take(pool.filter(fnStrict), []);
    if(o.length < 2) o = take(pool.filter(k => fnLoose(k) && !o.includes(k)), o);
    return o;
  }
  if(S.mode === 'kanji'){
    // 漢字→よみ：ダミーの「よみ」が答えの漢字の正しいよみと重ならないようにする
    const others = pick(
      k => k.k !== item.k && !shareReading(k, item),
      k => k.k !== item.k && k.y !== item.y,
      k => shortY(k.y),
    );
    return shuffle([
      {label: shortY(item.y), ok: true},
      ...others.map(o => ({label: shortY(o.y), ok: false})),
    ]);
  } else {
    // よみ→漢字：ダミーの漢字が、問題に出ているよみを持っていないようにする
    const shown = (item.op ? (item.kp + item.op) : item.r);
    const others = pick(
      k => k.k !== item.k && !readingSet(k).has(shown) && !readingSet(k).has(item.r),
      k => k.k !== item.k,
      k => k.k,
    );
    return shuffle([
      {label: item.k, ok: true},
      ...others.map(o => ({label: o.k, ok: false})),
    ]);
  }
}

function renderQ(){
  const item = S.queue[S.pos];
  $('q-num').textContent = `${S.pos+1} / ${S.queue.length}`;
  $('q-bar').style.width = `${(S.pos+1)/S.queue.length*100}%`;
  $('q-unit').textContent = `📖 ${item.u}`;
  const masu = $('q-masu'), txt = $('q-text'), note = $('okuri-note');
  if(S.mode === 'kanji'){
    $('q-ask').textContent = 'つぎの 漢字の よみかたは どれ？';
    masu.className = 'masu masu-kanji';
    txt.textContent = item.k;
    note.hidden = true;
  } else {
    $('q-ask').textContent = 'この よみかたの 漢字は どれ？';
    masu.className = 'masu masu-yomi';
    txt.innerHTML = item.op
      ? `<span style="color:var(--blue)">${item.kp}</span><span class="okuri">${item.op}</span>`
      : `<span style="color:var(--blue)">${item.r}</span>`;
    note.hidden = !item.op;
  }
  const wrap = $('choices');
  wrap.className = 'choices';
  wrap.innerHTML = '';
  makeChoices(item).forEach((ch,ci)=>{
    const b = document.createElement('button');
    b.className = `choice c${ci}`;
    b.innerHTML = `<span class="num">${'①②③'[ci]}</span><span class="lab">${ch.label}</span>`;
    b.addEventListener('click', ()=> judge(ch.ok, b));
    wrap.appendChild(b);
  });
}

function judge(ok, btn){
  const item = S.queue[S.pos];
  const wrap = $('choices');
  wrap.classList.add('locked');
  [...wrap.children].forEach(c=>{ if(c!==btn) c.classList.add('dim'); });
  if(ok) S.score++;
  else if(!S.wrong.some(w=>w.k===item.k && w.y===item.y)) S.wrong.push(item);

  const card = $('result-card');
  card.className = 'result-card ' + (ok ? 'ok':'ng');
  $('mark-ok').toggleAttribute('hidden', !ok);
  $('mark-ng').toggleAttribute('hidden', ok);
  $('verdict-word').textContent = ok ? 'せいかい！' : 'ざんねん！';
  $('ans-kanji').textContent = item.k;
  $('ans-yomi').innerHTML = item.op
    ? `${item.y.replace(item.r, `<span>${item.kp}</span><span class="okuri">${item.op}</span>`)}`
    : item.y;
  $('ans-imi').innerHTML = `<b>つかいかた</b>　${item.i}`;
  $('btn-retry').hidden = ok;
  $('overlay').classList.add('show');
}

$('btn-retry').addEventListener('click', ()=>{
  $('overlay').classList.remove('show');
  renderQ(); // 同じ問題を選択肢を変えて再出題
});
$('btn-next').addEventListener('click', ()=>{
  $('overlay').classList.remove('show');
  S.pos++;
  if(S.pos < S.queue.length){ saveProgress(); renderQ(); }
  else { clearProgress(); showEnd(); }
});

// ---------- けっか ----------
function showEnd(){
  const n = S.queue.length, perfect = S.score === n;
  $('hanamaru').toggleAttribute('hidden', !perfect);
  $('end-title').textContent = perfect ? 'ぜんもん せいかい！' : 'おつかれさま！';
  $('end-score').innerHTML = `<b>${S.score}</b> ／ ${n} もん せいかい`;
  $('end-msg').textContent = perfect
    ? '花まる！すごい！'
    : (S.wrong.length ? `まちがえた もんだい：${S.wrong.length}もん` : '');
  $('btn-wrong-only').hidden = S.wrong.length === 0;
  show('end');
}
$('btn-wrong-only').addEventListener('click', ()=> startQuiz(S.wrong.slice()));
$('btn-again').addEventListener('click', ()=> startQuiz());
$('btn-home').addEventListener('click', ()=> show('home'));

// アプリを閉じる／タブを切り替える時にも保存（クイズ中のみ）
function autosaveIfQuizzing(){
  if(screens.quiz.classList.contains('active') && S.pos < S.queue.length) saveProgress();
}
document.addEventListener('visibilitychange', ()=>{ if(document.hidden) autosaveIfQuizzing(); });
window.addEventListener('pagehide', autosaveIfQuizzing);
