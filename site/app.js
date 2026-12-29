const { days, prices, latest, scale } = JSON.parse(document.getElementById('data').textContent);
const $ = id => document.getElementById(id);
const fmt = v => v.toFixed(2).replace('.', ',');
const asDate = d => new Date(d + 'T00:00:00Z');
const part = (d, o) => asDate(d).toLocaleDateString('id-ID', { timeZone: 'UTC', ...o });
const calm = matchMedia('(prefers-reduced-motion: reduce)');
let day = latest, target = 'abs';

function fill() {
  const v = days[day][target], m = scale[target], wait = v.a === null;
  const today = day === new Date().toISOString().slice(0, 10);
  const what = target === 'abs' ? 'Harga penutupan' : 'Rentang High-Low';
  $('p-board').textContent = today ? 'Prediksi hari ini' : day === latest ? 'Prediksi terbaru' : { masuk: 'Masuk kisaran', meleset: 'Meleset' }[v.s] ?? 'Menunggu hasil';
  $('p-month').textContent = part(day, { month: 'long' });
  $('p-year').textContent = day.slice(0, 4);
  $('p-num').textContent = +day.slice(8);
  $('p-wd').textContent = part(day, { weekday: 'long' });
  $('p-lead').textContent = wait ? `${what} ditebak sekitar` : `${what} ternyata`;
  $('p-big').textContent = fmt(wait ? v.pred : v.a) + '%';
  $('p-range').textContent = `Kisaran 80%: ${fmt(v.lo)} sampai ${fmt(v.hi)}%`;
  const p = prices[target];
  $('p-note').textContent = !wait ? `Tebakannya ${fmt(v.pred)}%`
    : !p ? 'Hasil asli ditulis besok pagi'
    : target === 'abs' ? `Sekitar ${p[0]} jika turun, ${p[1]} jika naik`
    : `Paling jauh ${p[0]} atau ${p[1]} jika searah`;
  const x = n => Math.min(n / m, 1) * 100 + '%';
  $('p-rng').style.left = x(v.lo);
  $('p-rng').style.width = (Math.min(v.hi, m) - v.lo) / m * 100 + '%';
  $('p-dot').hidden = wait;
  if (!wait) $('p-dot').style.left = x(v.a);
  $('pad').dataset.s = v.s;
  document.querySelectorAll('button.day').forEach(b => b.setAttribute('aria-pressed', b.dataset.d === day));
}

function tear() {
  if (calm.matches) return;
  const old = $('sheet').cloneNode(true);
  old.removeAttribute('id'); old.removeAttribute('aria-live'); old.setAttribute('aria-hidden', 'true');
  old.querySelectorAll('[id]').forEach(e => e.removeAttribute('id'));
  old.classList.add('torn');
  $('sheet').parentNode.append(old);
  old.animate([
    { transform: 'none', opacity: 1, boxShadow: '0 0 0 #0b3a5500' },
    { transform: 'translateY(14px) rotate(-3deg)', opacity: 1, boxShadow: '0 16px 28px #0b3a5566', offset: .25 },
    { transform: 'translate(-26px, 280px) rotate(-10deg)', opacity: 1, boxShadow: '0 24px 36px #0b3a5544', offset: .75 },
    { transform: 'translate(-40px, 420px) rotate(-14deg)', opacity: 0, boxShadow: '0 30px 40px #0b3a5500' },
  ], { duration: 700, easing: 'cubic-bezier(.3,.1,.4,1)' }).finished.finally(() => old.remove());
}

document.querySelectorAll('button.day').forEach(b => b.addEventListener('click', () => {
  if (b.dataset.d === day) return;
  tear(); day = b.dataset.d; fill();
  $('pad').scrollIntoView({ block: 'nearest', behavior: calm.matches ? 'auto' : 'smooth' });
}));
document.querySelectorAll('input[name=t]').forEach(r => {
  const set = () => { target = document.body.dataset.t = r.value; fill(); };
  r.addEventListener('change', set);
  if (r.checked) target = document.body.dataset.t = r.value;
});

// bulan terbaru dulu; tanpa JS semua bulan tampil berurutan
const months = [...document.querySelectorAll('.month')];
let at = 0;
function show() {
  months.forEach((m, i) => m.hidden = i !== at);
  $('m-name').textContent = months[at].dataset.m;
  $('prev').disabled = at === months.length - 1;
  $('next').disabled = at === 0;
}
$('prev').onclick = () => { at++; show(); };
$('next').onclick = () => { at--; show(); };
$('pager').hidden = false;
document.documentElement.classList.add('ready');
show(); fill();
