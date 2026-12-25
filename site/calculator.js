const calculator = document.querySelector('.calc');
const lines = calculator.querySelector('.lines');
const template = calculator.querySelector('template');
const currency = calculator.querySelector('[name=currency]');
const problem = calculator.querySelector('.problem');
const result = calculator.querySelector('output');

// Accepts 1,800.50 and 1.800,50. The last separator is the decimal one, unless exactly three digits follow it.
function amount(text) {
  let value = text.replace(/[\s'’$€£¥₺₹]/g, '');
  if (!value) return 0;
  if (!/^\d[\d.,]*$|^[.,]\d+$/.test(value)) return NaN;
  const last = Math.max(value.lastIndexOf('.'), value.lastIndexOf(','));
  if (last >= 0) {
    const whole = value.slice(0, last), rest = value.slice(last + 1), mark = value[last];
    const groups = rest.length === 3 && whole !== '' && !/^0+$/.test(whole) && !(whole.match(/[.,]/g) || []).some(m => m !== mark);
    if (!groups && whole.includes(mark)) return NaN;
    value = groups ? whole.replace(/[.,]/g, '') + rest : `${whole.replace(/[.,]/g, '') || 0}.${rest || 0}`;
  }
  return Number(value);
}

function update() {
  let year = 0, wrong = 0;
  for (const line of lines.children) {
    const field = line.querySelector('[name=amount]');
    const value = amount(field.value), isWrong = Number.isNaN(value);
    field.setAttribute('aria-invalid', isWrong);
    if (isWrong) wrong += 1; else year += value * line.querySelector('[name=often]').value;
  }
  const money = value => new Intl.NumberFormat('en-US', { style: 'currency', currency: currency.value }).format(value);
  problem.textContent = wrong ? 'Amounts can only be numbers, such as 1800 or 39.50. The marked ones are not counted.' : '';
  result.querySelector('strong').textContent = money(year / 12);
  result.querySelector('.year').textContent = `${money(year)} a year`;
}

function add(name = '', often = '12') {
  const line = template.content.firstElementChild.cloneNode(true);
  line.querySelector('[name=name]').value = name;
  line.querySelector('[name=often]').value = often;
  line.querySelector('button').onclick = () => {
    const next = line.nextElementSibling || line.previousElementSibling;
    line.remove();
    (next ? next.querySelector('[name=name]') : calculator.querySelector('.add')).focus();
    update();
  };
  lines.append(line);
  return line;
}

[['Rent or mortgage'], ['Electricity'], ['Internet'], ['Phone'], ['Car insurance', '1'], ['Subscriptions']].forEach(row => add(...row));
calculator.querySelector('.add').onclick = () => { add().querySelector('input').focus(); update(); };
calculator.addEventListener('input', update);
calculator.hidden = false;
update();
