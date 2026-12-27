// The app window on the homepage. drawings.py draws its first look and supplies the data.
{
  const data = JSON.parse(document.getElementById('demo-data').textContent);
  const expenses = data.expenses.map(([name, category, amount, times, when, countdown, isEstimate]) =>
    ({name, category, amount, times, when, countdown, isEstimate, yearly: amount * times}));
  const {categories, income} = data;
  const hoursAMonth = 40 * 52 / 12;
  const views = {
    all: ['All expenses', 'layers', () => true],
    monthly: ['Monthly', 'repeat', e => e.times === 12],
    yearly: ['Yearly', 'calendar', e => e.times === 1],
    estimates: ['Estimates', 'equal-approximately', e => e.isEstimate],
  };
  // What each button above the window shows.
  const starts = [{}, {hours: true}, {view: 'Car'}, {query: 'insurance'}, {chosen: 'group:Home'}];

  const win = document.getElementById('win');
  const caption = document.getElementById('cap');
  const buttons = [...document.querySelectorAll('[data-t]')];
  const phone = matchMedia('(max-width:720px)');
  const fresh = () => ({view: 'all', hours: false, query: null, chosen: null, closed: new Set()});
  let state = fresh(), rows = [], active = 0;

  const yearly = list => list.reduce((sum, e) => sum + e.yearly, 0);
  const escape = text => text.replace(/[&<>"]/g, c => `&#${c.charCodeAt(0)};`);
  const icon = (name, size, kind = '') => data.icons[name].replace('ic s17 ', `ic s${size} ${kind}`);
  const dollars = amount => '$' + Math.round(amount).toLocaleString('en-US');
  const exact = amount => '$' + amount.toLocaleString('en-US', {minimumFractionDigits: amount % 1 ? 2 : 0});
  const hours = cost => {
    const time = cost * hoursAMonth / income, minutes = Math.round(time * 60), tenths = Math.round(time * 10) / 10;
    return minutes < 60 ? `${minutes} min` : `${(tenths < 10 ? tenths : Math.round(time)).toLocaleString('en-US')} hr`;
  };
  const cost = amount => state.hours ? hours(amount) : dollars(amount);

  function bar(list, only) {
    const parts = categories
      .map(([title, name]) => [yearly(list.filter(e => e.category === title)) / 12, name])
      .filter(([amount]) => amount).sort((a, b) => b[0] - a[0]);
    const total = parts.reduce((sum, [amount]) => sum + amount, 0);
    const left = state.view === 'all' ? `<i style="flex:${(income - total) / total} 0 0"></i>` : '';
    return `<div class="sb">${parts.map(([amount, name]) =>
      `<i class="b-${name}${only && only !== name ? ' pale' : ''}" style="flex:${Math.max(amount / total, .012)} 0 0"></i>`).join('')}${left}</div>`;
  }

  function row(e, isOnPage) {
    const id = 'expense:' + e.name, isYearly = e.times === 1;
    rows.push(id);
    // The iPhone shows the monthly share of a yearly bill.
    const isShare = isYearly && !isOnPage && state.view === 'all' && phone.matches && !state.hours;
    const share = state.view === 'yearly' ? e.yearly : e.yearly / 12;
    const amount = state.hours ? hours(share) : isShare ? dollars(share) : exact(e.amount);
    const rhythm = isYearly && (state.hours || isShare) ? `${state.hours ? hours(e.amount) : exact(e.amount)} a year`
      : isOnPage || phone.matches && !isYearly ? '' : isYearly ? 'Yearly' : 'Monthly';
    const query = state.query?.trim().replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    const name = query ? e.name.replace(new RegExp(query, 'i'), '<mark>$&</mark>') : e.name;
    return `<div class="er${state.chosen === id ? ' pick' : ''}" data-id="${id}"><span><span class="nm">${name}</span>${e.countdown ? `<i>${e.countdown}</i>` : ''}</span>`
      + `<em>${[rhythm, e.when].filter(Boolean).join(', ')}</em><b>${e.isEstimate ? `<u>~${amount}</u>` : amount}</b></div>`;
  }

  function group(title, name, total, list, isOnPage) {
    const id = 'group:' + title, inside = () => list.map(e => row(e, isOnPage)).join('');
    const label = `${icon(name, 19, 'c-' + name)}<strong>${title}</strong>`;
    if (state.query !== null) return `<div class="gh">${label}<em>${total}</em></div>${inside()}`;
    rows.push(id);
    const isClosed = state.closed.has(title);
    return `<button type="button" class="gh${isClosed ? ' shut' : ''}${state.chosen === id ? ' pick' : ''}" aria-expanded="${!isClosed}" data-id="${id}">`
      + `${label}${icon('chevron-down', 15)}<em>${total}</em></button>${isClosed ? '' : inside()}`;
  }

  function list() {
    rows = [];
    const query = state.query?.trim().toLowerCase();
    const page = query ? null : categories.find(([title]) => title === state.view);
    const shown = expenses.filter(e => query ? `${e.name} ${e.category}`.toLowerCase().includes(query)
      : page ? e.category === state.view : views[state.view][2](e));
    const total = yearly(shown), isYear = state.view === 'yearly' && !query, isAll = state.view === 'all' && !query;
    const monthly = `<b>${cost(total / 12)}</b> ${state.hours && isAll ? `out of ${hours(income)} a month` : 'a month'}`;
    const out = [`<div class="lh"><div class="lt"><strong>${query ? 'Results' : page ? state.view : views[state.view][0]}</strong>`
      + `<small>${shown.length} expense${shown.length === 1 ? '' : 's'}</small></div><div>`
      + `<button type="button" class="big" title="Switch between money and hours"><span>${isYear ? `<b>${cost(total)}</b> a year` : monthly}</span>`
      + `<small>${isYear ? `${cost(total / 12)} a month` : `${cost(total)} a year`}</small></button></div></div>`];
    if (!shown.length) return out[0] + '<div class="none">No expenses found.</div>';
    if (!query) out.push(page ? bar(expenses, page[1]) : bar(shown));
    if (isAll) out.push(state.hours
      ? `<div class="lf"><span><strong>${hours(income - total / 12)}</strong> of work left for everything else</span></div>`
      : `<div class="lf"><span><strong>${dollars(income - Math.round(total / 12))}</strong> left</span><em>of ${dollars(income)} a month</em></div>`);
    if (page) {
      for (const [title, name, times, period] of [['Monthly', 'repeat', 12, 'month'], ['Yearly', 'calendar', 1, 'year']]) {
        const inside = shown.filter(e => e.times === times);
        if (inside.length) out.push(group(title, name, `${cost(inside.reduce((sum, e) => sum + e.amount, 0))} a ${period}`, inside, true));
      }
    } else {
      for (const [title, name] of categories) {
        const inside = shown.filter(e => e.category === title).sort((a, b) => b.yearly - a.yearly);
        if (inside.length) out.push(group(title, name, isYear ? `${cost(yearly(inside))} a year` : `${cost(yearly(inside) / 12)} a month`, inside));
      }
    }
    return out.join('');
  }

  function draw() {
    const link = (view, title, name, amount, kind) =>
      `<button type="button" class="sr${state.view === view ? ' on' : ''}" data-view="${view}">${icon(name, 17, kind)}<span>${title}</span><em>${cost(amount)}</em></button>`;
    const main = Object.entries(views).map(([view, [title, name, test]]) =>
      link(view, title, name, yearly(expenses.filter(test)) / (view === 'yearly' ? 1 : 12)));
    const pages = categories.map(([title, name]) =>
      link(title, title, name, yearly(expenses.filter(e => e.category === title)) / 12, 'c-' + name));
    const field = state.query === null ? ''
      : `<label class="box">${icon('search', 15)}<input id="find" aria-label="Search" autocomplete="off" value="${escape(state.query)}"></label>`;
    win.classList.toggle('finding', state.query !== null);
    win.innerHTML = `<div class="side"><div class="lights"><i></i><i></i><i></i></div>${main.join('')}<div class="sh"><span>Categories</span>${icon('plus', 16)}</div>${pages.join('')}</div>`
      + `<div class="list">${list()}</div>${field}<div class="tools">${icon('file-plus', 16)}${icon('plus', 17)}</div>`;
    const input = document.getElementById('find');
    if (input) input.oninput = () => {
      state.query = input.value;
      state.chosen = null;
      win.querySelector('.list').innerHTML = list();
    };
  }

  /// Draws again without losing the place, the focus or sight of the chosen row.
  function redraw(focus) {
    const top = win.querySelector('.list').scrollTop;
    draw();
    const list = win.querySelector('.list');
    list.scrollTop = top;
    if (focus) (win.querySelector(focus) ?? win).focus({preventScroll: true});
    const chosen = list.querySelector('.pick');
    if (!chosen) return;
    const a = chosen.getBoundingClientRect(), b = list.getBoundingClientRect();
    if (state.chosen === rows[0]) list.scrollTop = 0;
    else if (a.bottom > b.bottom - 20) list.scrollTop += a.bottom - b.bottom + 20;
    else if (a.top < b.top + 20) list.scrollTop -= b.top - a.top + 20;
  }

  function mark(index) {
    active = index;
    buttons.forEach((button, i) => button.setAttribute('aria-pressed', i === index));
    if (index >= 0) caption.textContent = buttons[index].querySelector('span').textContent;
  }

  const markCurrent = () => mark(state.query !== null ? 3 : state.hours ? 1 : state.view === 'all' ? 0 : state.view in views ? -1 : 2);

  function open(view) {
    Object.assign(state, {view, query: null, chosen: null});
    state.closed.clear();
    markCurrent();
  }

  buttons.forEach((button, index) => button.onclick = () => {
    state = {...fresh(), ...starts[index]};
    mark(index);
    draw();
  });

  win.onclick = event => {
    const link = event.target.closest('[data-view]'), item = event.target.closest('[data-id]');
    if (link) {
      open(link.dataset.view);
      draw();
      win.querySelector(`[data-view="${state.view}"]`).focus({preventScroll: true});
    } else if (event.target.closest('.big')) {
      state.hours = !state.hours;
      markCurrent();
      redraw('.big');
    } else if (item) {
      state.chosen = item.dataset.id;
      const [kind, title] = state.chosen.split(':');
      if (kind === 'group' && !state.closed.delete(title)) state.closed.add(title);
      redraw(kind === 'group' ? `[data-id="${state.chosen}"]` : null);
    }
  };

  function press(event) {
    if (event.metaKey || event.ctrlKey) return;
    const isTyping = event.target.id === 'find', isInside = win.contains(event.target);
    if (isTyping && !['ArrowDown', 'ArrowUp', 'Escape'].includes(event.key)) return;
    if (event.key === 'Enter' && isInside && event.target.matches('.sr,.big')) return;
    const index = rows.indexOf(state.chosen);
    const [kind, title] = state.chosen?.split(':') ?? [];
    const isGroup = kind === 'group';
    const groups = rows.filter(id => id.startsWith('group:')).map(id => id.slice(6));
    if (event.key === 'ArrowDown') state.chosen = rows[Math.min(index + 1, rows.length - 1)];
    else if (event.key === 'ArrowUp') state.chosen = rows[index < 0 ? rows.length - 1 : Math.max(index - 1, 0)];
    else if (event.key === 'ArrowLeft' && event.altKey) {
      // The category takes over from an expense that goes out of sight.
      if (kind && !isGroup) state.chosen = rows.slice(0, index).findLast(id => id.startsWith('group:')) ?? null;
      groups.forEach(name => state.closed.add(name));
    } else if (event.key === 'ArrowLeft' && isGroup) state.closed.add(title);
    else if (event.key === 'ArrowRight' && event.altKey) state.closed.clear();
    else if (event.key === 'ArrowRight' && isGroup) state.closed.delete(title);
    else if (event.key === 'Enter' && isGroup && categories.some(([name]) => name === title)) open(title);
    else if (event.key === 'Escape' && (state.query !== null || state.view !== 'all')) open('all');
    else return;
    event.preventDefault();
    redraw(isTyping && state.query !== null ? '#find' : isInside ? '#win' : null);
  }

  win.onkeydown = press;
  // Right after a click on Keyboard, the keys work without going into the window first.
  buttons[4].onkeydown = event => { if (active === 4) press(event); };
  phone.onchange = draw;
  draw();
}
