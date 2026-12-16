function estimate(manual, review, repair, setup) {
  if (![manual, review, repair, setup].every(n => Number.isInteger(n) && n >= 0 && n <= 9999)) {
    return null;
  }
  const weekly = review + repair;
  const saved = manual - weekly;
  const weeks = setup === 0 ? 0 : saved > 0 ? Math.ceil(setup / saved) : null;
  return { weekly, saved, weeks };
}

function startCalculator() {
  const byId = id => document.getElementById(id);
  const form = byId('inputs');
  const format = n => n.toLocaleString('ja-JP');

  function render() {
    const values = ['manual', 'review', 'repair', 'setup'].map(name => form.elements[name].valueAsNumber);
    const result = estimate(...values);
    byId('results').hidden = !result;
    byId('error').hidden = Boolean(result);
    if (!result) return;

    const [manual] = values;
    const { weekly, saved, weeks } = result;
    const max = Math.max(1, manual, weekly);
    byId('outcome').textContent = saved > 0 ? '短縮できる時間' : saved < 0 ? '増える作業時間' : '作業時間の差なし';
    byId('minutes').textContent = format(Math.abs(saved));
    byId('before').textContent = format(manual) + ' 分';
    byId('after').textContent = format(weekly) + ' 分';
    byId('manualBar').style.width = manual / max * 100 + '%';
    byId('autoBar').style.width = weekly / max * 100 + '%';
    byId('weeks').textContent = weeks === null ? '回収できません' : weeks === 0 ? '初期負担なし' : format(weeks) + ' 週間';
  }

  form.addEventListener('input', render);
  form.addEventListener('reset', () => setTimeout(render, 0));
  form.addEventListener('submit', event => event.preventDefault());
  render();
}

if (typeof module !== 'undefined') module.exports = { estimate };
else startCalculator();
