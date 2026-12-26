/* =====================================================================
   facilitator.js: the facilitator (instructor) page.
   1. Sign-in (facilitator ID and password)
   2. Which cohorts this facilitator may work on, and for how long
   3. Task board, repo tracker, add task, students

   What is real protection and what is not:
   - Real: the database rules. Only an Editor of the page can write tasks,
     read submissions or create students. A visitor without that access gets
     nothing, whatever this file says.
   - Not real: limiting a facilitator to their assigned cohorts and dates.
     That is done here in the page. Another Editor who bypasses the page could
     still read other cohorts. The database cannot tell cohorts apart.
   ===================================================================== */
BTT.pages.facilitator = function () {
  'use strict';
  var B = BTT, h = B.h, str = B.str, num = B.num;
  var R = document.getElementById('page-facilitator');
  var $ = function (s) { return R.querySelector(s); };

  var ctx, state = {
    account: null, signedIn: false,
    cohorts: [], assignments: [], tasks: [], subs: [], roster: [],
    cohortId: '', group: 'course', repoView: 'task', mineOnly: false,
    tab: 'repos', tabPicked: false, editingId: null, confirmId: null, confirmAcctId: null, resetAcctId: null,
    live: { cohorts: false, assignments: false, tasks: false, subs: false, roster: false },
    openStu: {}, error: '', slow: false, loggingIn: false, unsubs: [], slowTimer: null
  };
  var throttle = B.throttle();

  /* ---------- 1. sign-in ---------- */
  function renderLanding() {
    $('#loginBtn').disabled = !ctx || ctx.blocked || state.loggingIn;
    var note = '';
    if (!ctx) note = 'Checking your account…';
    else if (ctx.blocked) note = 'This page needs you to be signed in to Claude. Open it from your Claude account, then sign in here.';
    else if (ctx.localMode) note = 'Local mode: data is saved only in this browser.';
    $('#modeNote').textContent = note;
  }
  $('#pwToggle').addEventListener('click', function () {
    var inp = $('#fPw'), show = inp.type === 'password';
    inp.type = show ? 'text' : 'password'; this.textContent = show ? 'Hide' : 'Show'; this.setAttribute('aria-pressed', show ? 'true' : 'false');
  });
  $('#loginForm').addEventListener('submit', async function (e) {
    e.preventDefault();
    var err = $('#loginErr');
    err.hidden = true;
    var fid = $('#fFid').value.trim(), pw = $('#fPw').value;
    if (!fid) return B.showErr(err, 'Enter your facilitator ID.');
    if (!pw) return B.showErr(err, 'Enter your password.');
    if (!B.haveCrypto) return B.showErr(err, 'This browser cannot check passwords here. Open the page over https.');
    if (!ctx || !ctx.db) return B.showErr(err, 'The page is still starting. Try again in a moment.');
    var wait = throttle.wait();
    if (wait) return B.showErr(err, 'Too many tries. Wait ' + wait + ' seconds and try again.');
    state.loggingIn = true; renderLanding();
    var acct = null, ok = false;
    try {
      acct = await B.findStaff(ctx.db, 'f', fid);
      ok = acct ? await B.checkSecret(pw, acct) : (await B.fakeCheck(pw), false);
    } catch (x) { state.loggingIn = false; renderLanding(); return B.showErr(err, 'Could not reach the account list. Check your connection and try again.'); }
    state.loggingIn = false; renderLanding();
    if (!ok || !acct || acct.role !== 'facilitator') { throttle.fail(); return B.showErr(err, 'Those details do not match an account.'); }
    throttle.ok();
    finishLogin(acct, $('#stayChk').checked, false);
  });
  // A facilitator sign-in also needs Editor access to this page in your Claude account.
  function finishLogin(acct, stay, silent) {
    var err = $('#loginErr');
    if (ctx.localMode) ctx.uid = acct.key;
    else {
      if (!ctx.uid) { if (!silent) B.showErr(err, 'Open this page while signed in to Claude.'); return false; }
      if (!ctx.canEdit) { if (!silent) B.showErr(err, 'Your Claude account does not have facilitator access to this page. Ask the admin to make you an Editor.'); return false; }
    }
    state.account = { key: acct.key, name: str(acct.name) };
    state.signedIn = true;
    if (stay) B.session.set('facilitator', { key: acct.key }); else B.session.clear('facilitator');
    $('#loginForm').reset();
    startData(); resetTaskForm(false); renderAll();
    if (!silent) B.toast('Signed in · ' + state.account.name);
    return true;
  }
  function signOut() {
    stopData(); B.session.clear('facilitator');
    state.signedIn = false; state.account = null;
    state.cohorts = []; state.assignments = []; state.tasks = []; state.subs = []; state.roster = [];
    state.cohortId = ''; state.editingId = null; state.confirmId = null; state.confirmAcctId = null; state.resetAcctId = null;
    state.tabPicked = false; state.error = ''; state.slow = false;
    state.live = { cohorts: false, assignments: false, tasks: false, subs: false, roster: false };
    setTab('repos'); renderAll();
  }

  /* ---------- 2. assigned cohorts ---------- */
  // An assignment is active from its start date up to and including its end date.
  // An empty end date means it has no end.
  function isActive(a, today) { return a.start <= today && (!a.end || today <= a.end); }
  function activeCohortIds() {
    var today = B.iso(new Date()), ids = [];
    state.assignments.forEach(function (a) { if (isActive(a, today) && ids.indexOf(a.cohortId) < 0 && cohortName(a.cohortId)) ids.push(a.cohortId); });
    return ids;
  }
  function myCohorts() { var ids = activeCohortIds(); return state.cohorts.filter(function (c) { return ids.indexOf(c.id) >= 0; }); }
  function cohortName(id) { for (var i = 0; i < state.cohorts.length; i++) if (state.cohorts[i].id === id) return state.cohorts[i].name || 'Untitled cohort'; return ''; }
  function ensureCohort() {
    var ids = activeCohortIds();
    if (!state.cohortId || ids.indexOf(state.cohortId) < 0) state.cohortId = ids[0] || '';
  }
  function tasksForCohort() { return state.tasks.filter(function (t) { return t.cohortId === state.cohortId; }); }
  function loaded() { return (state.live.cohorts || state.cohorts.length > 0) && state.live.assignments && (state.live.tasks || state.tasks.length > 0); }
  function assignmentNote() {
    var today = B.iso(new Date()), parts = [];
    state.assignments.forEach(function (a) {
      var n = cohortName(a.cohortId); if (!n) return;
      if (isActive(a, today)) parts.push(n + (a.end ? ' until ' + B.fmtShort(a.end) : ''));
    });
    return parts.join(' · ');
  }

  /* ---------- 3. board and tools ---------- */
  function renderBar() {
    if (!state.signedIn) { B.bar.stats(null); B.bar.who(''); return; }
    var now = Date.now(), list = tasksForCohort(), over = 0, soon = 0, next = null, nextS = null;
    list.forEach(function (t) {
      var s = B.dueStatus(t, now);
      if (s.k === 'over') over++; else if (s.k === 'soon') soon++;
      if ((s.k === 'soon' || s.k === 'up') && (!next || t.due < next.due)) { next = t; nextS = s; }
    });
    B.bar.stats({ over: over, soon: soon, all: list.length,
      next: next ? 'Next due: ' + B.taskName(next) + ' · ' + nextS.text.toLowerCase() + ' (' + B.fmtDate(next.due) + ')' : 'Next due: nothing scheduled' });
    B.bar.who('Facilitator · ' + state.account.name + (ctx.localMode ? ' · local' : ''));
  }
  function renderSelect() {
    var sel = $('#cohortSel'), mine = myCohorts();
    sel.replaceChildren();
    if (!mine.length) { sel.append(h('option', { value: '', text: loaded() ? 'No active cohort' : 'Loading…' })); sel.disabled = true; return; }
    sel.disabled = false;
    mine.forEach(function (c) { sel.append(h('option', { value: c.id, text: c.name || 'Untitled cohort' })); });
    sel.value = state.cohortId;
  }
  function actionsCell(t) {
    var td = h('td', { class: 'actions' });
    if (state.confirmId === t.id) {
      td.append(h('span', { class: 'confirm-q', text: 'Delete this task?' }),
        h('button', { type: 'button', class: 'btn sm', text: 'Delete', onclick: function () { deleteTask(t.id); } }),
        h('button', { type: 'button', class: 'btn sm ghost', text: 'Keep', onclick: function () { state.confirmId = null; renderBoard(); } }));
    } else {
      td.append(h('button', { type: 'button', class: 'btn sm ghost', text: 'Edit', 'aria-label': 'Edit ' + B.taskName(t), onclick: function () { startEdit(t); } }),
        h('button', { type: 'button', class: 'btn sm ghost', text: 'Delete', 'aria-label': 'Delete ' + B.taskName(t), onclick: function () { state.confirmId = t.id; renderBoard(); } }));
    }
    return td;
  }
  function renderBoard() {
    var body = $('#boardBody');
    body.replaceChildren();
    var cname = cohortName(state.cohortId), note = assignmentNote();
    $('#boardSub').textContent = cname ? cname + ' · every task, in order.' : 'Every task, with its dates and instructor.';
    if (!state.signedIn) return;
    if (state.error) { body.append(B.emptyBlock('Tasks could not load', 'The task store refused the request (' + state.error + '). Reload the page. If it keeps happening, ask the admin to check your access.')); return; }
    if (!loaded()) { body.append(B.emptyBlock(state.slow ? 'Taking longer than usual' : 'Loading', state.slow ? 'The task list has not answered yet. It will appear here as soon as it does.' : 'Fetching your cohorts and tasks.')); return; }
    if (!state.cohortId) {
      var up = state.assignments.filter(function (a) { return a.start > B.iso(new Date()) && cohortName(a.cohortId); }).sort(function (a, b) { return a.start.localeCompare(b.start); })[0];
      body.append(B.emptyBlock('No active cohort', up
        ? 'Your next assignment is ' + cohortName(up.cohortId) + ', starting ' + B.fmtDate(up.start) + '.'
        : 'You are not assigned to a cohort right now. Ask the admin to assign you to one.'));
      return;
    }
    var list = tasksForCohort();
    if (!list.length) {
      body.append(B.emptyBlock('No tasks in ' + cname + ' yet', 'Add the first task. Students see it here right away.',
        h('button', { type: 'button', class: 'btn', text: 'Add the first task', onclick: function () { setTab('task'); focusSide(); } })));
      return;
    }
    var now = Date.now(), sorted = B.sortTasks(list, state.group), tr = h('tr', null), last = null;
    ['Course', 'Issued', 'Instructor', 'Due', 'Status'].forEach(function (x) { tr.append(h('th', { scope: 'col', text: x })); });
    tr.append(h('th', { scope: 'col' }, h('span', { class: 'sr', text: 'Actions' })));
    var tbody = h('tbody');
    sorted.forEach(function (t) {
      var g = B.groupLabel(t, state.group);
      if (g !== last) { tbody.append(h('tr', { class: 'grp' }, h('th', { colspan: 6, scope: 'colgroup', text: g }))); last = g; }
      var s = B.dueStatus(t, now), hasDue = !!B.parseISO(t.due);
      tbody.append(h('tr', null,
        h('td', { class: 'c-course' }, h('span', { class: 'course', text: t.course || 'Untitled course' }), t.title ? h('span', { class: 'note', text: t.title }) : null),
        h('td', { class: 'mono', 'data-label': 'Issued', text: B.fmtDate(t.issued) || '—' }),
        h('td', { 'data-label': 'Instructor', text: t.instructor || '—' }),
        h('td', { class: 'mono' + (hasDue ? '' : ' dim'), 'data-label': 'Due', text: hasDue ? B.fmtDate(t.due) : 'None issued' }),
        h('td', { 'data-label': 'Status' }, h('span', { class: 'pill ' + s.k, text: s.text })),
        actionsCell(t)));
    });
    body.append(h('table', { class: 'ledger' }, h('caption', { class: 'sr', text: 'Tasks for ' + cname }), h('thead', null, tr), tbody));
    if (note) body.append(h('p', { class: 'assign-note', text: 'Your active assignments: ' + note }));
  }
  function focusSide() { if (window.matchMedia && window.matchMedia('(max-width: 1039px)').matches) $('#side').scrollIntoView({ block: 'start' }); }

  // Repo tracker (read only): by task or by student
  var repoTok = 0;
  async function renderRepos() {
    if (!state.signedIn) return;
    var tok = ++repoTok, box = $('#repoList');
    if (!state.live.subs) { box.replaceChildren(h('p', { class: 'sub', text: 'Loading…' })); return; }
    if (!state.cohortId) { box.replaceChildren(h('p', { class: 'sub', text: 'You have no active cohort, so there is nothing to track.' })); return; }
    var tasks = B.sortTasks(tasksForCohort(), 'issued');
    if (state.mineOnly) tasks = tasks.filter(function (t) { return t.issuedBy === state.account.key; });
    var subs = state.subs.filter(function (s) { return s.cohortId === state.cohortId; });
    var ps = {};
    if (subs.length && ctx.user) { try { ps = await ctx.user.profiles(subs.map(function (s) { return s.id; })); } catch (e) { ps = {}; } }
    if (tok !== repoTok) return;
    var rows = subs.map(function (s) { return { s: s, name: s.name || (ps[s.id] && ps[s.id].name) || '' }; });
    rows.sort(function (a, b) { return (a.name || '￿').localeCompare(b.name || '￿') || a.s.id.localeCompare(b.s.id); });
    var anon = 0; rows.forEach(function (r) { if (!r.name) { anon++; r.name = 'Student ' + anon; } });
    box.replaceChildren();
    $('#repoSub').textContent = cohortName(state.cohortId) + ' · ' + subs.length + (subs.length === 1 ? ' student has' : ' students have') + ' submitted or joined · ' +
      tasks.length + (tasks.length === 1 ? ' task' : ' tasks') + (state.mineOnly ? ' issued by you.' : ' issued.');
    if (!tasks.length) { box.append(h('p', { class: 'sub', text: state.mineOnly ? 'You have not issued any tasks in this cohort yet. Untick the box to see every task.' : 'No tasks in this cohort yet.' })); return; }
    if (!subs.length) { box.append(h('p', { class: 'sub', text: 'No students yet. A student appears here after they sign in.' })); return; }
    function linkLine(l) {
      var href = l ? B.safeHref(str(l.url)) : '';
      if (!l) return h('span', { class: 'dim', text: 'Not submitted' });
      return href ? h('a', { href: href, target: '_blank', rel: 'noopener noreferrer', text: href.replace(/^https:\/\//, '') }) : h('span', { class: 'dim', text: 'Link is not a valid https address' });
    }
    function det(key, title, count, total, ul) {
      var pct = total ? Math.round(count / total * 100) : 0;
      var d = h('details', { class: 'stu', ontoggle: function (e) { state.openStu[key] = e.target.open; } },
        h('summary', null, h('span', { class: 'stu-name', text: title }), h('span', { class: 'stu-count', text: count + ' / ' + total }),
          h('span', { class: 'meter', role: 'img', 'aria-label': pct + ' percent submitted' }, h('i', { style: 'width:' + pct + '%' }))), ul);
      if (state.openStu[key]) d.setAttribute('open', '');
      return d;
    }
    var list = h('div', { class: 'stu-list' });
    if (state.repoView === 'task') {
      tasks.forEach(function (t) {
        var ul = h('ul', { class: 'stu-links' }), n = 0;
        rows.forEach(function (r) { var l = (r.s.links || {})[t.id]; if (l) n++; ul.append(h('li', null, h('span', { class: 'course', text: r.name }), linkLine(l))); });
        list.append(det('task:' + t.id, B.taskName(t), n, rows.length, ul));
      });
    } else {
      rows.forEach(function (r) {
        var links = r.s.links || {}, n = 0, ul = h('ul', { class: 'stu-links' });
        tasks.forEach(function (t) { if (links[t.id]) n++; ul.append(h('li', null, h('span', { class: 'course', text: B.taskName(t) }), linkLine(links[t.id]))); });
        list.append(det('stu:' + r.s.id, r.name, n, tasks.length, ul));
      });
    }
    box.append(list);
  }
  Array.prototype.forEach.call(R.querySelectorAll('[data-rv]'), function (b) {
    b.addEventListener('click', function () {
      state.repoView = b.getAttribute('data-rv');
      Array.prototype.forEach.call(R.querySelectorAll('[data-rv]'), function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      renderRepos();
    });
  });
  $('#mineChk').addEventListener('change', function (e) { state.mineOnly = e.target.checked; renderRepos(); });

  // Tabs
  var TABS = ['repos', 'task', 'students'];
  var TAB_IDS = { repos: ['tabBtnRepos', 'tabRepos'], task: ['tabBtnTask', 'tabTask'], students: ['tabBtnStudents', 'tabStudents'] };
  function setTab(name) {
    state.tab = name;
    TABS.forEach(function (k) {
      var b = document.getElementById(TAB_IDS[k][0]), p = document.getElementById(TAB_IDS[k][1]), on = k === name;
      b.setAttribute('aria-selected', on ? 'true' : 'false'); b.tabIndex = on ? 0 : -1; p.hidden = !on;
    });
    if (name === 'repos') renderRepos();
  }
  TABS.forEach(function (k) { document.getElementById(TAB_IDS[k][0]).addEventListener('click', function () { setTab(k); }); });
  $('.tabs').addEventListener('keydown', function (e) {
    var i = TABS.indexOf(state.tab), n = -1;
    if (e.key === 'ArrowRight') n = (i + 1) % TABS.length; else if (e.key === 'ArrowLeft') n = (i + TABS.length - 1) % TABS.length;
    else if (e.key === 'Home') n = 0; else if (e.key === 'End') n = TABS.length - 1;
    if (n < 0) return;
    e.preventDefault(); setTab(TABS[n]); document.getElementById(TAB_IDS[TABS[n]][0]).focus();
  });

  // Task form
  function updateTaskFormFor() {
    var c = cohortName(state.cohortId);
    $('#taskFormFor').textContent = c ? (state.editingId ? 'Editing a task in ' + c + '.' : 'Adding to ' + c + '.') : 'You have no active cohort, so you cannot add tasks yet.';
    $('#taskSubmit').disabled = !c;
  }
  function updateDatalists() {
    function fill(id, vals) { var dl = document.getElementById(id); dl.replaceChildren(); Object.keys(vals).sort().forEach(function (v) { dl.append(h('option', { value: v })); }); }
    var c = {}, i = {};
    state.tasks.forEach(function (t) { if (t.course) c[t.course] = 1; if (t.instructor) i[t.instructor] = 1; });
    fill('courseList', c); fill('instrList', i);
  }
  function resetTaskForm(keep) {
    var f = $('#taskForm').elements;
    f.note.value = ''; f.due.value = ''; f.desc.value = ''; f.res.value = '';
    if (!keep) { f.course.value = ''; f.instructor.value = state.account ? state.account.name : ''; f.issued.value = B.iso(new Date()); }
    state.editingId = null;
    $('#taskFormH').textContent = 'Add a task'; $('#taskSubmit').textContent = 'Add task'; $('#taskCancel').hidden = true; $('#taskErr').hidden = true;
    updateTaskFormFor();
  }
  function startEdit(t) {
    var f = $('#taskForm').elements;
    state.editingId = t.id;
    f.course.value = t.course; f.note.value = t.title; f.instructor.value = t.instructor; f.issued.value = t.issued; f.due.value = t.due; f.desc.value = t.description;
    f.res.value = t.resources.map(function (r) { return r.title ? r.title + ' | ' + r.url : r.url; }).join('\n');
    $('#taskFormH').textContent = 'Edit task'; $('#taskSubmit').textContent = 'Save changes'; $('#taskCancel').hidden = false; $('#taskErr').hidden = true;
    updateTaskFormFor(); setTab('task'); focusSide(); f.course.focus({ preventScroll: true });
  }
  // One source link per line: "Title | https://link" or just "https://link".
  function parseResources(text) {
    var out = [], lines = text.split('\n');
    for (var i = 0; i < lines.length; i++) {
      var line = lines[i].trim();
      if (!line) continue;
      var title = '', url = line, p = line.lastIndexOf('|');
      if (p >= 0) { title = line.slice(0, p).trim(); url = line.slice(p + 1).trim(); }
      var clean = B.cleanUrl(url);
      if (!clean) return { error: 'Source line ' + (i + 1) + ' needs a full https:// link.' };
      out.push({ title: title.slice(0, 120), url: clean });
    }
    if (out.length > 12) return { error: 'Add at most 12 source links.' };
    return { list: out };
  }
  $('#taskCancel').addEventListener('click', function () { resetTaskForm(false); });
  $('#taskForm').addEventListener('submit', async function (e) {
    e.preventDefault();
    var f = e.target.elements, err = $('#taskErr'), btn = $('#taskSubmit');
    err.hidden = true;
    var course = f.course.value.trim(), note = f.note.value.trim(), instructor = f.instructor.value.trim(), issued = f.issued.value, due = f.due.value, desc = f.desc.value.trim();
    if (!state.cohortId) return B.showErr(err, 'You have no active cohort.');
    if (!course) return B.showErr(err, 'Enter the course name.');
    if (!note) return B.showErr(err, 'Enter a task title. Students click it to open the task.');
    if (!instructor) return B.showErr(err, 'Enter the instructor.');
    if (!B.parseISO(issued)) return B.showErr(err, 'Pick the date the task was issued.');
    if (due && !B.parseISO(due)) return B.showErr(err, 'That due date is not valid. Clear it to use None issued.');
    if (due && due < issued) return B.showErr(err, 'The due date is before the date issued.');
    var pr = parseResources(f.res.value);
    if (pr.error) return B.showErr(err, pr.error);
    btn.disabled = true;
    var data = { course: course, title: note, instructor: instructor, issued: issued, due: due, description: desc, resources: pr.list };
    try {
      if (state.editingId) { await ctx.db.doc('tasks/' + state.editingId).update(data); B.toast('Task updated'); resetTaskForm(false); }
      else {
        await ctx.db.collection('tasks').add(Object.assign({ cohortId: state.cohortId, issuedBy: state.account.key, createdAt: Date.now() }, data));
        B.toast('Task added to ' + cohortName(state.cohortId)); resetTaskForm(true); f.note.focus();
      }
    } catch (x) { B.showErr(err, 'That did not save. The task may have been deleted, or you may not have Editor access.'); }
    btn.disabled = !cohortName(state.cohortId);
  });
  async function deleteTask(id) {
    try { await ctx.db.doc('tasks/' + id).delete(); if (state.editingId === id) resetTaskForm(false); B.toast('Task deleted'); }
    catch (e) { B.toast('Could not delete the task.'); }
    state.confirmId = null; renderBoard();
  }

  // Students: add students to a cohort you are assigned to, reset passwords, delete.
  // A sign-in record goes in "accounts" (hashes only). The readable details (ID, email) go in "roster".
  async function createStudent(name, sid, email, cohortId, pw) {
    name = name.trim(); sid = sid.trim(); email = email.trim();
    if (!name) return { error: 'Enter the full name.' };
    if (!sid) return { error: 'Enter a student ID.' };
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) return { error: 'Enter a valid student email.' };
    if (!cohortId || activeCohortIds().indexOf(cohortId) < 0) return { error: 'Pick one of your active cohorts.' };
    if (pw.length < 8) return { error: 'Use a password of 8 characters or more.' };
    if (!B.haveCrypto) return { error: 'This browser cannot hash passwords here. Open the page over https.' };
    try {
      var key = await B.keyOf('s', sid), ek = await B.keyOf('e', email);
      if ((await ctx.db.doc('accounts/' + key).get()).exists) return { error: 'That student ID is already registered.' };
      var dupe = await ctx.db.collection('accounts').where('emailKey', '==', ek).limit(1).get();
      if (!dupe.empty) return { error: 'That email is already registered.' };
      var sec = await B.makeSecret(pw);
      await ctx.db.doc('accounts/' + key).set({ role: 'student', name: name, cohortId: cohortId, emailKey: ek, salt: sec.salt, iter: sec.iter, hash: sec.hash, createdAt: Date.now() });
      await ctx.db.doc('roster/' + key).set({ role: 'student', name: name, studentId: sid, email: email, cohortId: cohortId, createdAt: Date.now() });
      return { ok: true };
    } catch (e) { return { error: 'That did not save. You may not have Editor access.' }; }
  }
  function renderRoster() {
    var ul = $('#rosterList'), sel = $('#aCohort'), keep = sel.value, mine = myCohorts();
    ul.replaceChildren(); sel.replaceChildren();
    if (!mine.length) sel.append(h('option', { value: '', text: 'No active cohort' }));
    mine.forEach(function (c) { sel.append(h('option', { value: c.id, text: c.name || 'Untitled cohort' })); });
    sel.value = keep && cohortName(keep) ? keep : (state.cohortId || '');
    if (!state.live.roster) { ul.append(h('li', null, h('span', { class: 'dim', text: 'Loading…' }))); return; }
    var ids = activeCohortIds();
    var rows = state.roster.filter(function (r) { return r.role === 'student' && ids.indexOf(r.cohortId) >= 0; }).sort(function (a, b) { return a.name.localeCompare(b.name); });
    if (!rows.length) { ul.append(h('li', null, h('span', { class: 'dim', text: 'No students in your cohorts yet.' }))); return; }
    rows.forEach(function (r) {
      var li = h('li', { class: 'acct' },
        h('span', { class: 'cl-name' }, h('span', { text: r.name }), h('span', { class: 'p-info', text: ' ' + r.studentId + ' · ' + r.email + ' · ' + cohortName(r.cohortId) })));
      if (state.resetAcctId === r.id) {
        var pw = h('input', { type: 'text', id: 'rp-' + r.id, placeholder: 'New password', autocomplete: 'off', 'aria-label': 'New password for ' + r.name });
        var msg = h('span', { class: 'err', role: 'alert', hidden: true });
        li.append(h('form', { class: 'inline-form', novalidate: true, onsubmit: async function (e) {
          e.preventDefault();
          if (pw.value.length < 8) { msg.textContent = 'Use a password of 8 characters or more.'; msg.hidden = false; return; }
          try { var sec = await B.makeSecret(pw.value); await ctx.db.doc('accounts/' + r.id).update({ salt: sec.salt, iter: sec.iter, hash: sec.hash }); }
          catch (x) { msg.textContent = 'That did not save.'; msg.hidden = false; return; }
          state.resetAcctId = null; B.toast('Password changed for ' + r.name); renderRoster();
        } }, pw, h('button', { type: 'submit', class: 'btn sm', text: 'Save' }),
          h('button', { type: 'button', class: 'btn sm ghost', text: 'Cancel', onclick: function () { state.resetAcctId = null; renderRoster(); } }), msg));
      } else if (state.confirmAcctId === r.id) {
        li.append(h('span', { class: 'confirm-q', text: 'Delete this student?' }),
          h('button', { type: 'button', class: 'btn sm', text: 'Delete', onclick: async function () {
            try { await ctx.db.doc('accounts/' + r.id).delete(); await ctx.db.doc('roster/' + r.id).delete(); B.toast('Student deleted'); } catch (x) { B.toast('Could not delete the student.'); }
            state.confirmAcctId = null; renderRoster(); } }),
          h('button', { type: 'button', class: 'btn sm ghost', text: 'Keep', onclick: function () { state.confirmAcctId = null; renderRoster(); } }));
      } else {
        li.append(h('button', { type: 'button', class: 'btn sm ghost', text: 'Reset password', 'aria-label': 'Reset password for ' + r.name,
          onclick: function () { state.resetAcctId = r.id; state.confirmAcctId = null; renderRoster(); var i = document.getElementById('rp-' + r.id); if (i) i.focus(); } }));
        li.append(h('button', { type: 'button', class: 'btn sm ghost', text: 'Delete', 'aria-label': 'Delete ' + r.name,
          onclick: function () { state.confirmAcctId = r.id; state.resetAcctId = null; renderRoster(); } }));
      }
      ul.append(li);
    });
  }
  $('#stuForm').addEventListener('submit', async function (e) {
    e.preventDefault();
    var err = $('#stuErr'), btn = $('#stuBtn');
    err.hidden = true; btn.disabled = true;
    var r = await createStudent($('#aName').value, $('#aSid').value, $('#aEmail').value, $('#aCohort').value, $('#aPw').value);
    btn.disabled = false;
    if (r.error) return B.showErr(err, r.error);
    B.toast('Student added. Share their ID and password with them.');
    var c = $('#aCohort').value; e.target.reset(); $('#aCohort').value = c; $('#aName').focus();
  });

  /* ---------- controls, render, data ---------- */
  $('#cohortSel').addEventListener('change', function (e) {
    state.cohortId = e.target.value; state.confirmId = null;
    if (state.editingId) resetTaskForm(false);
    renderAll();
  });
  Array.prototype.forEach.call(R.querySelectorAll('[data-group]'), function (b) {
    b.addEventListener('click', function () {
      state.group = b.getAttribute('data-group');
      Array.prototype.forEach.call(R.querySelectorAll('[data-group]'), function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      renderBoard();
    });
  });
  function renderAll() {
    $('#landing').hidden = state.signedIn;
    $('#shell').hidden = !state.signedIn;
    if (!state.signedIn) { renderLanding(); renderBar(); return; }
    ensureCohort();
    renderSelect(); renderBar(); renderBoard();
    if (!state.tabPicked && loaded() && state.live.cohorts) { state.tabPicked = true; setTab(state.cohortId && !tasksForCohort().length ? 'task' : 'repos'); }
    renderRepos(); updateDatalists(); updateTaskFormFor();
    if (state.resetAcctId === null) renderRoster();
  }
  function stopData() {
    state.unsubs.forEach(function (u) { try { u(); } catch (e) {} });
    state.unsubs = [];
    if (state.slowTimer) { clearTimeout(state.slowTimer); state.slowTimer = null; }
  }
  function startData() {
    stopData();
    var db = ctx.db;
    state.slowTimer = setTimeout(function () { if (!loaded()) { state.slow = true; renderBoard(); } }, 10000);
    function fail(e) { state.error = (e && e.code) || 'unavailable'; renderAll(); }
    state.unsubs.push(db.collection('cohorts').onSnapshot(function (snap) {
      state.cohorts = snap.docs.map(function (d) { var x = d.data() || {}; return { id: d.id, name: str(x.name), createdAt: num(x.createdAt) }; }).sort(function (a, b) { return b.createdAt - a.createdAt; });
      if (!snap.metadata.fromCache) state.live.cohorts = true; renderAll();
    }, fail));
    state.unsubs.push(db.collection('assignments').where('staffKey', '==', state.account.key).onSnapshot(function (snap) {
      state.assignments = snap.docs.map(function (d) { var x = d.data() || {}; return { id: d.id, cohortId: str(x.cohortId), start: str(x.start), end: str(x.end) }; });
      if (!snap.metadata.fromCache) state.live.assignments = true; renderAll();
    }, fail));
    state.unsubs.push(db.collection('tasks').onSnapshot(function (snap) {
      state.tasks = snap.docs.map(function (d) { return B.normTask(d.id, d.data()); });
      if (!snap.metadata.fromCache) state.live.tasks = true; renderAll();
    }, fail));
    state.unsubs.push(db.collection('submissions').onSnapshot(function (snap) {
      state.subs = snap.docs.map(function (d) { var x = d.data() || {}; return { id: d.id, cohortId: str(x.cohortId), name: str(x.name), links: (x.links && typeof x.links === 'object') ? x.links : {} }; });
      if (!snap.metadata.fromCache) state.live.subs = true; renderRepos();
    }, fail));
    state.unsubs.push(db.collection('roster').onSnapshot(function (snap) {
      state.roster = snap.docs.map(function (d) { var x = d.data() || {}; return { id: d.id, role: str(x.role), name: str(x.name), studentId: str(x.studentId), email: str(x.email), cohortId: str(x.cohortId) }; });
      if (!snap.metadata.fromCache) state.live.roster = true; renderRoster();
    }, fail));
  }

  (async function init() {
    B.bar.onSignOut(signOut);
    $('#taskForm').elements.issued.value = B.iso(new Date());
    renderAll();
    setInterval(function () { if (state.signedIn && !state.confirmId) { renderBar(); renderBoard(); } }, 60000);
    ctx = await B.boot();
    renderAll();
    var saved = B.session.get('facilitator');
    if (saved && ctx.db && !ctx.blocked) {
      try {
        var d = await ctx.db.doc('staff/' + saved.key).get();
        if (d.exists && d.data().role === 'facilitator') { $('#stayChk').checked = true; finishLogin(Object.assign({ key: saved.key }, d.data()), true, true); }
        else B.session.clear('facilitator');
      } catch (e) {}
    }
  })();
};
