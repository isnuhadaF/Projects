/* =====================================================================
   student.js: the student page.
   1. Sample task scroll on the landing page
   2. Student sign-in
   3. Pending and Submitted panes, task detail, submitting a repo link
   This file contains no staff features. Students never receive that code.
   ===================================================================== */
BTT.pages.student = function () {
  'use strict';
  // Wire up the side nav and views for the signed-in area.
  BTT.shell.init(document.getElementById('shell'));
  var B = BTT, h = B.h, str = B.str, num = B.num;
  var R = document.getElementById('page-student');
  var $ = function (s) { return R.querySelector(s); };

  var ctx, state = {
    account: null, signedIn: false, cohorts: [], tasks: [], me: { cohortId: '', links: {} }, cohortId: '',
    openTaskId: null, submitFor: null, linkMsg: {}, saving: false, loggingIn: false,
    live: { cohorts: false, tasks: false, me: false }, error: '', slow: false, unsubs: [], slowTimer: null
  };
  var throttle = B.throttle();

  /* ---------- 1. sample task scroll ---------- */
  // Each row: course, title, instructor, days since issued (negative), days until due (null = None issued).
  var MOCK = [
    { name: 'Cohort 12 · Jul 2026', tasks: [
      ['Java Fundamentals', 'Arrays and loops exercises', 'Ms Ade', -6, 1],
      ['Git & Version Control', 'Branching and merge conflicts lab', 'Mr Okafor', -4, 2],
      ['SQL & Databases', 'Design a library schema', 'Dr Bello', -9, 4],
      ['Python Basics', 'File reader mini project', 'Ms Eze', -3, 5],
      ['Networking Basics', 'Subnet worksheet', 'Mr Okafor', -2, 7],
      ['Web Development', 'Responsive landing page', 'Ms Ade', -1, 9],
      ['Data Structures', 'Implement a linked list', 'Dr Bello', 0, 12],
      ['Secure Coding', 'Fix five input validation bugs', 'Ms Eze', 0, 15],
      ['Java Fundamentals', 'Capstone idea proposal', 'Ms Ade', 0, null]
    ] },
    { name: 'Cohort 13 · Oct 2026', tasks: [
      ['Python Basics', 'Functions and recursion drills', 'Ms Eze', -5, 0],
      ['Web Development', 'Build a to-do list in HTML and JS', 'Ms Ade', -7, 3],
      ['Git & Version Control', 'Pull request practice', 'Mr Okafor', -2, 4],
      ['Java Fundamentals', 'Classes and objects quiz', 'Ms Ade', -3, 6],
      ['SQL & Databases', 'Joins workshop', 'Dr Bello', -1, 8],
      ['Data Structures', 'Stacks and queues', 'Dr Bello', 0, 10],
      ['Networking Basics', 'Packet capture report', 'Mr Okafor', 0, 14],
      ['Secure Coding', 'Password storage essay', 'Ms Eze', 0, 18],
      ['Python Basics', 'Reading list notes', 'Ms Eze', -1, null]
    ] },
    { name: 'Cohort 14 · Nov 2026', tasks: [
      ['Networking Basics', 'OSI model flash cards', 'Mr Okafor', -3, 1],
      ['Python Basics', 'Variables and types exercises', 'Ms Eze', -4, 2],
      ['Git & Version Control', 'First repo and README', 'Mr Okafor', -5, 3],
      ['Web Development', 'HTML forms practice', 'Ms Ade', -2, 5],
      ['Java Fundamentals', 'Hello World to calculator', 'Ms Ade', -1, 6],
      ['SQL & Databases', 'SELECT basics worksheet', 'Dr Bello', 0, 8],
      ['Data Structures', 'Big O reading response', 'Dr Bello', 0, 11],
      ['Secure Coding', 'Threat model a login form', 'Ms Eze', 0, 16],
      ['Web Development', 'Portfolio outline', 'Ms Ade', 0, null]
    ] }
  ];

  function feedItem(t, now) {
    var s = B.dueStatus(t, now);
    return h('li', { class: 'fitem' },
      h('div', { class: 'f-top' }, h('span', { class: 'f-course', text: t.course }), h('span', { class: 'pill ' + s.k, text: s.text })),
      h('span', { class: 'f-title', text: t.title }),
      h('span', { class: 'f-meta', text: t.instructor + ' · issued ' + B.fmtShort(t.issued) + ' · due ' + (B.parseISO(t.due) ? B.fmtShort(t.due) : 'None issued') }));
  }
  function renderFeeds() {
    var box = $('#feedCols');
    box.replaceChildren();
    var today = new Date(), now = today.getTime();
    MOCK.forEach(function (c) {
      var items = c.tasks.map(function (r) {
        return { course: r[0], title: r[1], instructor: r[2], issued: B.iso(B.addDays(today, r[3])), due: r[4] === null ? '' : B.iso(B.addDays(today, r[4])) };
      });
      // In order of timing. Subjects and instructors are mixed on purpose.
      items.sort(function (a, b) { return B.dueKey(a).localeCompare(B.dueKey(b)) || a.issued.localeCompare(b.issued); });
      function list(dup) {
        var ul = h('ul', { class: 'fitems' + (dup ? ' dup' : ''), 'aria-hidden': dup ? 'true' : null });
        items.forEach(function (t) { ul.append(feedItem(t, now)); });
        return ul;
      }
      var track = h('div', { class: 'feed-track', style: '--dur:' + (items.length * 5) + 's' }, list(false), list(true));
      box.append(h('section', { class: 'feed', 'aria-label': c.name }, h('h3', null, h('span', { text: c.name }), h('span', { text: items.length + ' tasks' })),
        h('div', { class: 'feed-win', tabindex: '0', role: 'region', 'aria-label': 'Tasks for ' + c.name }, track)));
    });
  }
  $('#pauseBtn').addEventListener('click', function () {
    var paused = $('.feeds').classList.toggle('paused');
    this.setAttribute('aria-pressed', paused ? 'true' : 'false');
    this.textContent = paused ? 'Resume scrolling' : 'Pause scrolling';
  });

  /* ---------- 2. sign-in ---------- */
  function renderLanding() {
    $('#loginBtn').disabled = !ctx || ctx.blocked || state.loggingIn;
    var note = '';
    if (!ctx) note = 'Checking your account…';
    else if (ctx.blocked) note = 'This page needs you to be signed in to Claude. Open it from your Claude account, then sign in here.';
    else if (ctx.localMode) note = 'Local mode: accounts, tasks and links are saved only in this browser.';
    $('#modeNote').textContent = note;
  }
  $('#pwToggle').addEventListener('click', function () {
    var inp = $('#fPw'), show = inp.type === 'password';
    inp.type = show ? 'text' : 'password';
    this.textContent = show ? 'Hide' : 'Show';
    this.setAttribute('aria-pressed', show ? 'true' : 'false');
  });

  $('#loginForm').addEventListener('submit', async function (e) {
    e.preventDefault();
    var err = $('#loginErr');
    err.hidden = true;
    var sid = $('#fStu').value.trim(), pw = $('#fPw').value;
    if (!sid) return B.showErr(err, 'Enter your student ID or email.');
    if (!pw) return B.showErr(err, 'Enter your password.');
    if (!B.haveCrypto) return B.showErr(err, 'This browser cannot check passwords here. Open the page over https.');
    if (!ctx || !ctx.db) return B.showErr(err, 'The page is still starting. Try again in a moment.');
    var wait = throttle.wait();
    if (wait) return B.showErr(err, 'Too many tries. Wait ' + wait + ' seconds and try again.');
    state.loggingIn = true; renderLanding();
    var acct = null, ok = false;
    try {
      acct = await B.findStudent(ctx.db, sid);
      ok = acct ? await B.checkSecret(pw, acct) : (await B.fakeCheck(pw), false);
    } catch (x) { state.loggingIn = false; renderLanding(); return B.showErr(err, 'Could not reach the account list. Check your connection and try again.'); }
    state.loggingIn = false; renderLanding();
    if (!ok || !acct || acct.role !== 'student') { throttle.fail(); return B.showErr(err, 'Those details do not match an account.'); }
    throttle.ok();
    finishLogin(acct, $('#stayChk').checked, false);
  });

  // Your Claude account sets what a sign-in may do. A student sign-in needs Contributor access.
  function finishLogin(acct, stay, silent) {
    var err = $('#loginErr');
    if (ctx.localMode) ctx.uid = acct.key;
    else {
      if (!ctx.uid) { if (!silent) B.showErr(err, 'Open this page while signed in to Claude.'); return false; }
      if (!ctx.canWrite) { if (!silent) B.showErr(err, 'Your Claude account can only view this page. Ask your instructor to make you a Contributor.'); return false; }
    }
    state.account = { key: acct.key, name: str(acct.name), cohortId: str(acct.cohortId) };
    state.signedIn = true;
    if (stay) B.session.set('student', { key: acct.key }); else B.session.clear('student');
    $('#loginForm').reset();
    startData();
    renderAll();
    if (!silent) B.toast('Signed in · ' + state.account.name);
    return true;
  }
  function signOut() {
    stopData();
    B.session.clear('student');
    state.signedIn = false; state.account = null; state.cohorts = []; state.tasks = []; state.me = { cohortId: '', links: {} };
    state.cohortId = ''; state.openTaskId = null; state.submitFor = null; state.linkMsg = {}; state.error = ''; state.slow = false;
    state.live = { cohorts: false, tasks: false, me: false };
    renderAll();
  }

  /* ---------- 3. panes, detail, submit ---------- */
  function tasksForCohort() { return state.tasks.filter(function (t) { return t.cohortId === state.cohortId; }); }
  function taskById(id) { for (var i = 0; i < state.tasks.length; i++) if (state.tasks[i].id === id) return state.tasks[i]; return null; }
  function cohortName(id) { for (var i = 0; i < state.cohorts.length; i++) if (state.cohorts[i].id === id) return state.cohorts[i].name; return ''; }
  function loaded() { return (state.live.cohorts || state.cohorts.length > 0) && (state.live.tasks || state.tasks.length > 0) && state.live.me; }
  function statusOf(t, now) {
    if ((state.me.links || {})[t.id]) return { k: 'done', text: 'Submitted' };
    return B.dueStatus(t, now);
  }

  function renderBar() {
    if (!state.signedIn) { B.bar.stats(null); B.bar.who(''); return; }
    var now = Date.now(), list = tasksForCohort(), over = 0, soon = 0, next = null, nextS = null;
    list.forEach(function (t) {
      var s = statusOf(t, now);
      if (s.k === 'over') over++; else if (s.k === 'soon') soon++;
      if ((s.k === 'soon' || s.k === 'up') && (!next || t.due < next.due)) { next = t; nextS = s; }
    });
    B.bar.stats({ over: over, soon: soon, all: list.length,
      next: next ? 'Next due: ' + B.taskName(next) + ' · ' + nextS.text.toLowerCase() + ' (' + B.fmtDate(next.due) + ')' : 'Next due: nothing scheduled' });
    B.bar.who('Student · ' + state.account.name + (ctx.localMode ? ' · local' : ''));
  }

  function taskCard(t, now, done, saved) {
    var s = done ? { k: 'done', text: 'Submitted' } : B.dueStatus(t, now);
    var hasDue = !!B.parseISO(t.due);
    return h('li', null, h('button', { type: 'button', class: 'tcard' + (state.openTaskId === t.id ? ' on' : ''),
      'aria-label': 'Open task: ' + B.taskName(t), onclick: function () { openTask(t.id); } },
      h('span', { class: 't-course', text: t.course || 'Untitled course' }),
      h('span', { class: 't-title', text: t.title || 'Untitled task' }),
      h('span', { class: 't-meta' },
        h('span', { class: 'pill ' + s.k, text: s.text }),
        h('span', { text: t.instructor || '—' }),
        h('span', { class: 'mono', text: done && saved && num(saved.at) ? 'Sent ' + new Date(saved.at).toLocaleDateString(undefined, { day: 'numeric', month: 'short' }) : 'Due ' + (hasDue ? B.fmtShort(t.due) : 'None issued') }))));
  }
  function paneBox(cls, title, count, emptyText, cards) {
    var pane = h('section', { class: 'pane ' + cls, 'aria-labelledby': 'pane-' + cls },
      h('h2', { id: 'pane-' + cls }, h('span', { text: title }), h('span', { class: 'n', text: String(count) })));
    if (!count) pane.append(h('p', { class: 'pane-empty', text: emptyText }));
    else { var ul = h('ul', { class: 'cards' }); cards.forEach(function (c) { ul.append(c); }); pane.append(ul); }
    return pane;
  }
  function renderBoard() {
    var body = $('#boardBody');
    body.replaceChildren();
    var cname = cohortName(state.cohortId);
    $('#boardSub').textContent = cname ? cname + ' · open a task to read it and submit.' : 'Your tasks, split into pending and submitted.';
    if (!state.signedIn) return;
    if (state.error) { body.append(B.emptyBlock('Tasks could not load', 'The task store refused the request (' + state.error + '). Reload the page. If it keeps happening, tell your instructor.')); return; }
    if (!loaded()) { body.append(B.emptyBlock(state.slow ? 'Taking longer than usual' : 'Loading tasks', state.slow ? 'The task list has not answered yet. It will appear here as soon as it does.' : 'Fetching your tasks.')); return; }
    if (!state.cohortId) { body.append(B.emptyBlock('No cohort on your account', 'Your account is not linked to a cohort that exists. Ask your instructor to fix it.')); return; }
    var list = tasksForCohort();
    if (!list.length) { body.append(B.emptyBlock('No tasks in ' + cname + ' yet', 'Nothing has been assigned yet. New tasks appear here as soon as your instructor adds them.')); return; }
    var links = state.me.links || {}, now = Date.now();
    var pending = list.filter(function (t) { return !links[t.id]; });
    var done = list.filter(function (t) { return links[t.id]; });
    pending.sort(function (a, b) { return B.dueKey(a).localeCompare(B.dueKey(b)) || a.issued.localeCompare(b.issued); });
    done.sort(function (a, b) { return num(links[b.id] && links[b.id].at) - num(links[a.id] && links[a.id].at); });
    body.append(h('div', { class: 'panes' },
      paneBox('pending', 'Pending', pending.length, 'Nothing waiting. You are all caught up.', pending.map(function (t) { return taskCard(t, now, false); })),
      paneBox('done', 'Submitted', done.length, 'Nothing submitted yet. Open a pending task and press Submit.', done.map(function (t) { return taskCard(t, now, true, links[t.id]); }))));
  }

  function openTask(id) {
    state.openTaskId = id; state.submitFor = null;
    renderBoard(); renderDetail();
    if (window.matchMedia && window.matchMedia('(max-width: 1039px)').matches) $('#side').scrollIntoView({ block: 'start' });
  }

  function renderDetail() {
    var box = $('#taskDetail');
    var a = document.activeElement, keepId = a && a.id && R.contains(a) ? a.id : null, keepVal = keepId ? a.value : null, s0 = null, e0 = null;
    try { s0 = a.selectionStart; e0 = a.selectionEnd; } catch (x) {}
    box.replaceChildren();
    var links = state.me.links || {}, list = tasksForCohort();
    $('#myProg').textContent = list.filter(function (t) { return links[t.id]; }).length + ' of ' + list.length + ' submitted';
    var t = state.openTaskId ? taskById(state.openTaskId) : null;
    if (t && t.cohortId !== state.cohortId) t = null;
    if (!t) {
      box.append(B.emptyBlock('Pick a task', list.length
        ? 'Open any task from the Pending or Submitted pane to read its full description, find source material and submit your repo link.'
        : 'No tasks yet. They appear here when your instructor adds them.'));
      return;
    }
    var now = Date.now(), s = statusOf(t, now), saved = links[t.id], d = h('div', { class: 'detail' });
    d.append(h('div', null, h('p', { class: 'd-course', text: t.course || 'Untitled course' }), h('h3', { text: t.title || 'Untitled task' })));
    d.append(h('dl', { class: 'd-meta' },
      h('div', null, h('dt', { text: 'Instructor' }), h('dd', { text: t.instructor || '—' })),
      h('div', null, h('dt', { text: 'Issued' }), h('dd', { class: 'mono', text: B.fmtDate(t.issued) || '—' })),
      h('div', null, h('dt', { text: 'Due' }), h('dd', { class: 'mono', text: B.parseISO(t.due) ? B.fmtDate(t.due) : 'None issued' })),
      h('div', null, h('dt', { text: 'Status' }), h('dd', null, h('span', { class: 'pill ' + s.k, text: s.text })))));
    d.append(h('div', { class: 'd-block' }, h('h4', { text: 'Description' }),
      h('p', { class: 'd-text' + (t.description ? '' : ' dim'), text: t.description || 'No description was added for this task.' })));
    var res = h('div', { class: 'd-block' }, h('h4', { text: 'Source material' }));
    var valid = t.resources.filter(function (r) { return r.url; });
    if (!valid.length) res.append(h('p', { class: 'dim', text: 'No source material was added for this task.' }));
    else {
      var ul = h('ul', { class: 'res' });
      valid.forEach(function (r) {
        var href = B.safeHref(r.url);
        ul.append(h('li', null, href ? h('a', { href: href, target: '_blank', rel: 'noopener noreferrer', text: r.title || href }) : h('span', { text: r.title || 'Link' }),
          h('span', { class: 'u', text: href ? href.replace(/^https:\/\//, '') : 'Not a valid https link' })));
      });
      res.append(ul);
    }
    d.append(res);

    // The Submit button comes first. Pressing it asks for the repo link.
    var sub = h('div', { class: 'submit-box' }, h('h4', { class: 'sr', text: 'Submit' }));
    if (saved) {
      var href = B.safeHref(str(saved.url));
      sub.append(h('div', { class: 'sent' }, h('strong', { text: 'Submitted' }),
        href ? h('a', { href: href, target: '_blank', rel: 'noopener noreferrer', text: href.replace(/^https:\/\//, '') }) : null,
        num(saved.at) ? h('span', { class: 'l-msg', text: new Date(saved.at).toLocaleString([], { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }) }) : null));
    }
    if (state.submitFor === t.id) {
      var input = h('input', { type: 'url', id: 'repoInput', placeholder: 'https://github.com/you/repo', autocomplete: 'off', 'aria-label': 'GitHub repo link for ' + B.taskName(t) });
      input.value = saved && saved.url ? str(saved.url) : '';
      var btn = h('button', { type: 'submit', class: 'btn', text: 'Save link' });
      var m = state.linkMsg[t.id];
      var msg = h('p', { class: 'l-msg' + (m ? ' err' : ''), role: m ? 'alert' : null, text: m || '' });
      sub.append(h('form', { novalidate: true, onsubmit: function (e) { e.preventDefault(); saveLink(t, input, btn, msg); } },
        h('div', { class: 'f' }, h('label', { for: 'repoInput', text: 'Your GitHub repo link for this task' }), input),
        h('div', { class: 'row' }, btn, h('button', { type: 'button', class: 'btn ghost', text: 'Cancel', onclick: function () { state.submitFor = null; state.linkMsg = {}; renderDetail(); } })),
        msg));
    } else {
      sub.append(h('div', { class: 'row' }, h('button', { type: 'button', class: 'btn', id: 'submitBtn', text: saved ? 'Update submission' : 'Submit',
        onclick: function () { state.submitFor = t.id; state.linkMsg = {}; renderDetail(); var i = $('#repoInput'); if (i) i.focus(); } })));
    }
    d.append(sub);
    box.append(d);
    if (keepId) {   // a live update redrew the panel: put the cursor back
      var n = document.getElementById(keepId);
      if (n) { if (keepVal !== null && n.tagName === 'INPUT') n.value = keepVal; n.focus({ preventScroll: true }); try { if (s0 !== null) n.setSelectionRange(s0, e0); } catch (x) {} }
    }
  }

  async function persistMe(next) {
    state.me = next;
    try { await ctx.db.doc('data/users/' + ctx.uid + '/me').set(next); } catch (e) { return { ok: false, stage: 'private' }; }
    try { await ctx.db.doc('submissions/' + ctx.uid).set({ cohortId: next.cohortId, name: state.account.name, links: next.links || {}, updatedAt: Date.now() }); }
    catch (e) { return { ok: false, stage: 'shared' }; }
    return { ok: true };
  }
  async function saveLink(t, input, btn, msg) {
    var url = B.cleanUrl(input.value.trim());
    if (!url) {
      state.linkMsg[t.id] = 'Use a full https:// link, like https://github.com/you/repo.';
      msg.className = 'l-msg err'; msg.setAttribute('role', 'alert'); msg.textContent = state.linkMsg[t.id];
      return;
    }
    if (state.saving) return;
    state.saving = true; btn.disabled = true; msg.className = 'l-msg'; msg.textContent = 'Saving…';
    var before = state.me, links = Object.assign({}, state.me.links || {});
    links[t.id] = { url: url, at: Date.now() };
    var r = await persistMe({ cohortId: state.cohortId, links: links });
    state.saving = false;
    if (r.ok) { state.submitFor = null; state.linkMsg = {}; B.toast('Submitted ' + B.taskName(t)); }
    else if (r.stage === 'shared') state.linkMsg[t.id] = 'Saved on your list, but your instructors cannot see it yet. Press Save link to try again.';
    else { state.me = before; state.linkMsg[t.id] = 'Could not save. Check your connection and try again.'; }
    renderAll();
  }

  /* ---------- data and start-up ---------- */
  function renderAll() {
    $('#landing').hidden = state.signedIn;
    $('#shell').hidden = !state.signedIn;
    if (!state.signedIn) renderLanding();
    renderBar(); renderBoard(); if (state.signedIn) renderDetail();
  }
  function stopData() {
    state.unsubs.forEach(function (u) { try { u(); } catch (e) {} });
    state.unsubs = [];
    if (state.slowTimer) { clearTimeout(state.slowTimer); state.slowTimer = null; }
  }
  function ensureCohort() {
    var ids = state.cohorts.map(function (c) { return c.id; });
    state.cohortId = state.account && ids.indexOf(state.account.cohortId) >= 0 ? state.account.cohortId : '';
  }
  function startData() {
    stopData();
    var db = ctx.db;
    state.slowTimer = setTimeout(function () { if (!loaded()) { state.slow = true; renderBoard(); } }, 10000);
    function fail(e) { state.error = (e && e.code) || 'unavailable'; renderAll(); }
    state.unsubs.push(db.collection('cohorts').onSnapshot(function (snap) {
      state.cohorts = snap.docs.map(function (d) { return { id: d.id, name: str((d.data() || {}).name) }; });
      if (!snap.metadata.fromCache) state.live.cohorts = true;
      ensureCohort(); renderAll();
    }, fail));
    state.unsubs.push(db.collection('tasks').onSnapshot(function (snap) {
      state.tasks = snap.docs.map(function (d) { return B.normTask(d.id, d.data()); });
      if (!snap.metadata.fromCache) state.live.tasks = true;
      renderAll();
    }, fail));
    state.unsubs.push(db.doc('data/users/' + ctx.uid + '/me').onSnapshot(function (snap) {
      var d = snap.exists ? snap.data() : null;
      // Do not let a live update wipe a link the student is saving right now.
      if (!state.saving) state.me = { cohortId: str(d && d.cohortId), links: (d && d.links && typeof d.links === 'object') ? d.links : {} };
      state.live.me = true; renderAll();
    }, fail));
  }

  (async function init() {
    B.bar.onSignOut(signOut);
    renderFeeds();
    renderAll();
    setInterval(function () { if (state.signedIn) { renderBar(); renderBoard(); } }, 60000);
    ctx = await B.boot();
    renderAll();
    // "Stay logged in": come back signed in if this tab remembered the account.
    var saved = B.session.get('student');
    if (saved && ctx.db && !ctx.blocked) {
      try {
        var d = await ctx.db.doc('accounts/' + saved.key).get();
        if (d.exists && d.data().role === 'student') { $('#stayChk').checked = true; finishLogin(Object.assign({ key: saved.key }, d.data()), true, true); }
        else B.session.clear('student');
      } catch (e) {}
    }
  })();
};