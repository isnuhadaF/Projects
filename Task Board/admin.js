/* =====================================================================
   admin.js: the admin console.
   The admin manages facilitators, creates cohorts and assigns each
   facilitator to a cohort for a stated period.

   Secure-by-design choices in this file
   1. The default login is admin / admin. It works only while no admin
      password exists, and only for the owner of the page. It is never
      stored. The first sign-in forces a new password (12+ characters).
   2. Real protection is in the database rules, not in this page: the
      "staff", "staffinfo", "assignments" and "cohorts" collections can be
      written only by the owner of the page. Even someone who reads this
      file cannot change them without that access.
   3. The admin is signed out after 15 minutes of no activity, and the
      session is never kept across reloads.
   4. The console lives at its own hidden address. That hides it from
      casual visitors. It is NOT protection: anyone who learns the address
      still has to pass the password and the owner check.
   ===================================================================== */
BTT.pages.admin = function () {
  'use strict';
  var B = BTT, h = B.h, str = B.str, num = B.num;
  // Only this page knows the facilitator address. The student page never carries it.
  var FAC_ROUTE = (window.BTT_ROUTES || {}).facilitator || 'portal-0hh3aj6hry';
  var R = document.getElementById('page-admin');
  var $ = function (s) { return R.querySelector(s); };
  var IDLE_MS = 15 * 60 * 1000;

  var ctx, adminKey = '', state = {
    signedIn: false, loggingIn: false, tab: 'fac',
    cohorts: [], staff: [], assignments: [], tasks: [],
    live: { cohorts: false, staff: false, assignments: false, tasks: false },
    confirm: null, reset: null, editAsg: null, unsubs: [], idleTimer: null
  };
  var throttle = B.throttle();

  /* ---------- sign-in ---------- */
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
    var name = $('#fAid').value.trim(), pw = $('#fPw').value;
    if (!name || !pw) return B.showErr(err, 'Enter the admin username and password.');
    if (!B.haveCrypto) return B.showErr(err, 'This browser cannot check passwords here. Open the page over https.');
    if (!ctx || !ctx.db) return B.showErr(err, 'The page is still starting. Try again in a moment.');
    var wait = throttle.wait();
    if (wait) return B.showErr(err, 'Too many tries. Wait ' + wait + ' seconds and try again.');
    state.loggingIn = true; renderLanding();
    var acct = null, ok = false, firstRun = false;
    try {
      acct = await B.findStaff(ctx.db, 'a', name);
      ok = acct ? (acct.role === 'admin' && await B.checkSecret(pw, acct)) : (await B.fakeCheck(pw), false);
      // No admin password exists yet: the default admin / admin is accepted once, to set a real password.
      firstRun = !acct && name.toLowerCase() === 'admin' && pw === 'admin';
    } catch (x) { state.loggingIn = false; renderLanding(); return B.showErr(err, 'Could not reach the account list. Check your connection and try again.'); }
    state.loggingIn = false; renderLanding();
    if (!ok && !firstRun) { throttle.fail(); return B.showErr(err, 'Those details do not match an account.'); }
    // The owner check comes after the password check so it reveals nothing to a guesser.
    if (!ctx.localMode) {
      if (!ctx.uid) return B.showErr(err, 'Open this page while signed in to Claude.');
      if (!ctx.isOwner) return B.showErr(err, 'The admin console is limited to the owner of this page.');
    }
    throttle.ok();
    adminKey = await B.keyOf('a', name);
    $('#loginForm').reset();
    if (firstRun) { $('#signinBox').hidden = true; $('#pwSetBox').hidden = false; $('#pwNew1').focus(); return; }
    enter();
  });

  // First sign-in: choose a real password before anything else is shown.
  $('#pwSetForm').addEventListener('submit', async function (e) {
    e.preventDefault();
    var err = $('#pwSetErr'), p1 = $('#pwNew1').value, p2 = $('#pwNew2').value;
    err.hidden = true;
    var problem = passwordProblem(p1);
    if (problem) return B.showErr(err, problem);
    if (p1 !== p2) return B.showErr(err, 'The two passwords do not match.');
    $('#pwSetBtn').disabled = true;
    try {
      var sec = await B.makeSecret(p1);
      await ctx.db.doc('staff/' + adminKey).set({ role: 'admin', name: 'Administrator', salt: sec.salt, iter: sec.iter, hash: sec.hash, createdAt: Date.now() });
    } catch (x) { $('#pwSetBtn').disabled = false; return B.showErr(err, 'That did not save. Only the owner of this page can set the admin password.'); }
    $('#pwSetBtn').disabled = false; $('#pwSetForm').reset();
    B.toast('Admin password set. The default login no longer works.');
    enter();
  });
  function passwordProblem(p) {
    if (p.length < 12) return 'Use at least 12 characters.';
    if (p.toLowerCase() === 'admin' || /^(admin|password)/i.test(p)) return 'Pick something that is not the default or a common word.';
    return '';
  }

  function enter() {
    state.signedIn = true;
    $('#pwSetBox').hidden = true; $('#signinBox').hidden = false;
    startData(); armIdle(); renderAll();
  }
  function signOut(reason) {
    stopData(); clearTimeout(state.idleTimer);
    state.signedIn = false; adminKey = '';
    state.cohorts = []; state.staff = []; state.assignments = []; state.tasks = [];
    state.live = { cohorts: false, staff: false, assignments: false, tasks: false };
    state.confirm = null; state.reset = null; state.editAsg = null; state.tab = 'fac'; setTab('fac');
    renderAll();
    if (reason) B.toast(reason);
  }
  // Sign out after 15 minutes with no activity.
  function armIdle() { clearTimeout(state.idleTimer); if (state.signedIn) state.idleTimer = setTimeout(function () { signOut('Signed out after 15 minutes of no activity.'); }, IDLE_MS); }
  ['pointerdown', 'keydown'].forEach(function (ev) { document.addEventListener(ev, function () { if (state.signedIn) armIdle(); }, true); });

  /* ---------- helpers ---------- */
  function cohortName(id) { for (var i = 0; i < state.cohorts.length; i++) if (state.cohorts[i].id === id) return state.cohorts[i].name || 'Untitled cohort'; return 'Deleted cohort'; }
  function staffName(key) { for (var i = 0; i < state.staff.length; i++) if (state.staff[i].id === key) return state.staff[i].name; return 'Removed facilitator'; }
  function asgStatus(a) {
    var today = B.iso(new Date());
    if (a.start > today) return { k: 'up', text: 'Starts ' + B.fmtShort(a.start) };
    if (a.end && a.end < today) return { k: 'none', text: 'Ended ' + B.fmtShort(a.end) };
    return { k: 'done', text: 'Active' + (a.end ? ' until ' + B.fmtShort(a.end) : '') };
  }
  function facilitatorAddress() {
    if (window.BTT_BUNDLE) return location.href.split('#')[0] + '#' + FAC_ROUTE;
    try { return new URL(FAC_ROUTE + '.html', location.href).href; } catch (e) { return FAC_ROUTE + '.html'; }
  }
  function simpleList(tabId) { return document.getElementById(tabId); }

  /* ---------- tabs ---------- */
  var TABS = ['fac', 'coh', 'asg', 'sec'];
  function setTab(name) {
    state.tab = name;
    TABS.forEach(function (k) {
      var b = document.getElementById('tabBtn-' + k), p = document.getElementById('tab-' + k), on = k === name;
      b.setAttribute('aria-selected', on ? 'true' : 'false'); b.tabIndex = on ? 0 : -1; p.hidden = !on;
    });
  }
  TABS.forEach(function (k) { document.getElementById('tabBtn-' + k).addEventListener('click', function () { setTab(k); }); });
  $('.tabs').addEventListener('keydown', function (e) {
    var i = TABS.indexOf(state.tab), n = -1;
    if (e.key === 'ArrowRight') n = (i + 1) % TABS.length; else if (e.key === 'ArrowLeft') n = (i + TABS.length - 1) % TABS.length;
    else if (e.key === 'Home') n = 0; else if (e.key === 'End') n = TABS.length - 1;
    if (n < 0) return;
    e.preventDefault(); setTab(TABS[n]); document.getElementById('tabBtn-' + TABS[n]).focus();
  });

  /* ---------- facilitators ---------- */
  $('#facForm').addEventListener('submit', async function (e) {
    e.preventDefault();
    var err = $('#facErr'), btn = $('#facBtn');
    err.hidden = true;
    var name = $('#facName').value.trim(), fid = $('#facId').value.trim(), pw = $('#facPw').value;
    if (!name) return B.showErr(err, 'Enter the full name.');
    if (!fid) return B.showErr(err, 'Enter a facilitator ID.');
    if (pw.length < 8) return B.showErr(err, 'Use a temporary password of 8 characters or more.');
    btn.disabled = true;
    try {
      var key = await B.keyOf('f', fid);
      if ((await ctx.db.doc('staff/' + key).get()).exists) { btn.disabled = false; return B.showErr(err, 'That facilitator ID is already taken.'); }
      var sec = await B.makeSecret(pw);
      await ctx.db.doc('staff/' + key).set({ role: 'facilitator', name: name, salt: sec.salt, iter: sec.iter, hash: sec.hash, createdAt: Date.now() });
      await ctx.db.doc('staffinfo/' + key).set({ name: name, facilitatorId: fid, createdAt: Date.now() });
      B.toast('Facilitator added. Share their ID and temporary password.');
      e.target.reset(); $('#facName').focus();
    } catch (x) { B.showErr(err, 'That did not save. Only the owner of this page can add facilitators.'); }
    btn.disabled = false;
  });
  function renderFacilitators() {
    var ul = $('#facList');
    ul.replaceChildren();
    if (!state.live.staff) { ul.append(h('li', null, h('span', { class: 'dim', text: 'Loading…' }))); return; }
    if (!state.staff.length) { ul.append(h('li', null, h('span', { class: 'dim', text: 'No facilitators yet. Add the first one above.' }))); return; }
    state.staff.slice().sort(function (a, b) { return a.name.localeCompare(b.name); }).forEach(function (f) {
      var n = state.assignments.filter(function (a) { return a.staffKey === f.id; }).length;
      var li = h('li', { class: 'acct' },
        h('span', { class: 'cl-name' }, h('span', { text: f.name }), h('span', { class: 'p-info', text: ' ID ' + f.facilitatorId + ' · ' + n + (n === 1 ? ' assignment' : ' assignments') })));
      if (state.reset === f.id) {
        var pw = h('input', { type: 'text', id: 'rp-' + f.id, placeholder: 'New password', autocomplete: 'off', 'aria-label': 'New password for ' + f.name });
        var msg = h('span', { class: 'err', role: 'alert', hidden: true });
        li.append(h('form', { class: 'inline-form', novalidate: true, onsubmit: async function (ev) {
          ev.preventDefault();
          if (pw.value.length < 8) { msg.textContent = 'Use a password of 8 characters or more.'; msg.hidden = false; return; }
          try { var sec = await B.makeSecret(pw.value); await ctx.db.doc('staff/' + f.id).update({ salt: sec.salt, iter: sec.iter, hash: sec.hash }); }
          catch (x) { msg.textContent = 'That did not save.'; msg.hidden = false; return; }
          state.reset = null; B.toast('Password changed for ' + f.name); renderFacilitators();
        } }, pw, h('button', { type: 'submit', class: 'btn sm', text: 'Save' }),
          h('button', { type: 'button', class: 'btn sm ghost', text: 'Cancel', onclick: function () { state.reset = null; renderFacilitators(); } }), msg));
      } else if (state.confirm === 'f:' + f.id) {
        li.append(h('span', { class: 'confirm-q', text: 'Delete and remove their assignments?' }),
          h('button', { type: 'button', class: 'btn sm', text: 'Delete', onclick: function () { deleteFacilitator(f); } }),
          h('button', { type: 'button', class: 'btn sm ghost', text: 'Keep', onclick: function () { state.confirm = null; renderFacilitators(); } }));
      } else {
        li.append(h('button', { type: 'button', class: 'btn sm ghost', text: 'Reset password', 'aria-label': 'Reset password for ' + f.name,
          onclick: function () { state.reset = f.id; state.confirm = null; renderFacilitators(); var i = document.getElementById('rp-' + f.id); if (i) i.focus(); } }));
        li.append(h('button', { type: 'button', class: 'btn sm ghost', text: 'Delete', 'aria-label': 'Delete ' + f.name,
          onclick: function () { state.confirm = 'f:' + f.id; state.reset = null; renderFacilitators(); } }));
      }
      ul.append(li);
    });
  }
  async function deleteFacilitator(f) {
    try {
      await ctx.db.doc('staff/' + f.id).delete(); await ctx.db.doc('staffinfo/' + f.id).delete();
      var mine = state.assignments.filter(function (a) { return a.staffKey === f.id; });
      for (var i = 0; i < mine.length; i++) await ctx.db.doc('assignments/' + mine[i].id).delete();
      B.toast('Facilitator deleted');
    } catch (e) { B.toast('Could not delete the facilitator.'); }
    state.confirm = null; renderFacilitators();
  }

  /* ---------- cohorts ---------- */
  $('#cohForm').addEventListener('submit', async function (e) {
    e.preventDefault();
    var err = $('#cohErr'), btn = $('#cohBtn'), inp = $('#cohName'), name = inp.value.trim();
    err.hidden = true;
    if (!name) return B.showErr(err, 'Enter a cohort name, like Cohort 14 · Jan 2027.');
    if (state.cohorts.some(function (c) { return c.name.toLowerCase() === name.toLowerCase(); })) return B.showErr(err, 'A cohort with that name already exists.');
    btn.disabled = true;
    try { await ctx.db.collection('cohorts').add({ name: name, createdAt: Date.now() }); inp.value = ''; B.toast(name + ' created'); }
    catch (x) { B.showErr(err, 'That did not save. Only the owner of this page can create cohorts.'); }
    btn.disabled = false;
  });
  function renderCohorts() {
    var ul = $('#cohList');
    ul.replaceChildren();
    if (!state.live.cohorts) { ul.append(h('li', null, h('span', { class: 'dim', text: 'Loading…' }))); return; }
    if (!state.cohorts.length) { ul.append(h('li', null, h('span', { class: 'dim', text: 'No cohorts yet. Create the first one above.' }))); return; }
    state.cohorts.forEach(function (c) {
      var n = state.tasks.filter(function (t) { return t.cohortId === c.id; }).length, a = state.assignments.filter(function (x) { return x.cohortId === c.id; }).length;
      var li = h('li', null, h('span', { class: 'cl-name', text: c.name || 'Untitled cohort' }),
        h('span', { class: 'badge', text: n + (n === 1 ? ' task' : ' tasks') }), h('span', { class: 'badge', text: a + (a === 1 ? ' assignment' : ' assignments') }));
      if (state.confirm === 'c:' + c.id) {
        li.append(h('span', { class: 'confirm-q', text: 'Delete this cohort?' }),
          h('button', { type: 'button', class: 'btn sm', text: 'Delete', onclick: async function () {
            try {
              for (var i = 0; i < state.assignments.length; i++) if (state.assignments[i].cohortId === c.id) await ctx.db.doc('assignments/' + state.assignments[i].id).delete();
              await ctx.db.doc('cohorts/' + c.id).delete(); B.toast('Cohort deleted');
            } catch (x) { B.toast('Could not delete the cohort.'); }
            state.confirm = null; renderCohorts(); } }),
          h('button', { type: 'button', class: 'btn sm ghost', text: 'Keep', onclick: function () { state.confirm = null; renderCohorts(); } }));
      } else {
        li.append(h('button', { type: 'button', class: 'btn sm ghost', text: 'Delete', disabled: n > 0, title: n > 0 ? 'Delete its tasks first' : null,
          'aria-label': 'Delete ' + (c.name || 'cohort'), onclick: function () { state.confirm = 'c:' + c.id; renderCohorts(); } }));
      }
      ul.append(li);
    });
  }

  /* ---------- assignments ---------- */
  function overlaps(a, b) { return a.start <= (b.end || '9999-12-31') && b.start <= (a.end || '9999-12-31'); }
  $('#asgForm').addEventListener('submit', async function (e) {
    e.preventDefault();
    var err = $('#asgErr'), btn = $('#asgBtn');
    err.hidden = true;
    var staffKey = $('#asgFac').value, cohortId = $('#asgCoh').value, start = $('#asgStart').value, end = $('#asgEnd').value;
    if (!staffKey) return B.showErr(err, 'Pick a facilitator. Add one in the Facilitators tab first.');
    if (!cohortId) return B.showErr(err, 'Pick a cohort. Create one in the Cohorts tab first.');
    if (!B.parseISO(start)) return B.showErr(err, 'Pick the start date.');
    if (end && !B.parseISO(end)) return B.showErr(err, 'That end date is not valid. Clear it for no end date.');
    if (end && end < start) return B.showErr(err, 'The end date is before the start date.');
    var cand = { start: start, end: end };
    if (state.assignments.some(function (a) { return a.staffKey === staffKey && a.cohortId === cohortId && overlaps(a, cand); }))
      return B.showErr(err, 'That facilitator already has this cohort in an overlapping period.');
    btn.disabled = true;
    try { await ctx.db.collection('assignments').add({ staffKey: staffKey, cohortId: cohortId, start: start, end: end, createdAt: Date.now() }); B.toast('Assignment saved'); $('#asgEnd').value = ''; }
    catch (x) { B.showErr(err, 'That did not save. Only the owner of this page can assign facilitators.'); }
    btn.disabled = false;
  });
  function renderAssignments() {
    var fs = $('#asgFac'), cs = $('#asgCoh'), kf = fs.value, kc = cs.value;
    fs.replaceChildren(); cs.replaceChildren();
    if (!state.staff.length) fs.append(h('option', { value: '', text: 'No facilitators yet' }));
    state.staff.slice().sort(function (a, b) { return a.name.localeCompare(b.name); }).forEach(function (f) { fs.append(h('option', { value: f.id, text: f.name })); });
    if (!state.cohorts.length) cs.append(h('option', { value: '', text: 'No cohorts yet' }));
    state.cohorts.forEach(function (c) { cs.append(h('option', { value: c.id, text: c.name })); });
    if (kf) fs.value = kf; if (kc) cs.value = kc;

    var ul = $('#asgList');
    ul.replaceChildren();
    if (!state.live.assignments) { ul.append(h('li', null, h('span', { class: 'dim', text: 'Loading…' }))); return; }
    if (!state.assignments.length) { ul.append(h('li', null, h('span', { class: 'dim', text: 'No assignments yet. A facilitator sees no cohort until you assign one.' }))); return; }
    state.assignments.slice().sort(function (a, b) { return b.start.localeCompare(a.start); }).forEach(function (a) {
      var s = asgStatus(a);
      var li = h('li', { class: 'acct' },
        h('span', { class: 'cl-name' }, h('span', { text: staffName(a.staffKey) + ' → ' + cohortName(a.cohortId) }),
          h('span', { class: 'p-info', text: ' ' + B.fmtDate(a.start) + ' to ' + (a.end ? B.fmtDate(a.end) : 'no end date') })),
        h('span', { class: 'pill ' + s.k, text: s.text }));
      if (state.editAsg === a.id) {
        var st = h('input', { type: 'date', id: 'ea-s', value: a.start, 'aria-label': 'Start date' }), en = h('input', { type: 'date', id: 'ea-e', value: a.end, 'aria-label': 'End date' });
        var msg = h('span', { class: 'err', role: 'alert', hidden: true });
        li.append(h('form', { class: 'inline-form', novalidate: true, onsubmit: async function (ev) {
          ev.preventDefault();
          if (!B.parseISO(st.value)) { msg.textContent = 'Pick the start date.'; msg.hidden = false; return; }
          if (en.value && en.value < st.value) { msg.textContent = 'The end date is before the start date.'; msg.hidden = false; return; }
          var cand = { start: st.value, end: en.value };
          if (state.assignments.some(function (o) { return o.id !== a.id && o.staffKey === a.staffKey && o.cohortId === a.cohortId && overlaps(o, cand); })) { msg.textContent = 'That overlaps another assignment for the same cohort.'; msg.hidden = false; return; }
          try { await ctx.db.doc('assignments/' + a.id).update({ start: st.value, end: en.value }); } catch (x) { msg.textContent = 'That did not save.'; msg.hidden = false; return; }
          state.editAsg = null; B.toast('Dates updated'); renderAssignments();
        } }, st, en, h('button', { type: 'submit', class: 'btn sm', text: 'Save' }),
          h('button', { type: 'button', class: 'btn sm ghost', text: 'Cancel', onclick: function () { state.editAsg = null; renderAssignments(); } }), msg));
      } else if (state.confirm === 'a:' + a.id) {
        li.append(h('span', { class: 'confirm-q', text: 'Remove this assignment?' }),
          h('button', { type: 'button', class: 'btn sm', text: 'Remove', onclick: async function () {
            try { await ctx.db.doc('assignments/' + a.id).delete(); B.toast('Assignment removed'); } catch (x) { B.toast('Could not remove it.'); }
            state.confirm = null; renderAssignments(); } }),
          h('button', { type: 'button', class: 'btn sm ghost', text: 'Keep', onclick: function () { state.confirm = null; renderAssignments(); } }));
      } else {
        li.append(h('button', { type: 'button', class: 'btn sm ghost', text: 'Change dates', onclick: function () { state.editAsg = a.id; state.confirm = null; renderAssignments(); } }),
          h('button', { type: 'button', class: 'btn sm ghost', text: 'Remove', onclick: function () { state.confirm = 'a:' + a.id; state.editAsg = null; renderAssignments(); } }));
      }
      ul.append(li);
    });
  }

  /* ---------- security tab ---------- */
  $('#secForm').addEventListener('submit', async function (e) {
    e.preventDefault();
    var err = $('#secErr'), btn = $('#secBtn');
    err.hidden = true;
    var cur = $('#cpCur').value, n1 = $('#cpNew').value, n2 = $('#cpNew2').value;
    if (!cur) return B.showErr(err, 'Enter your current password.');
    var problem = passwordProblem(n1);
    if (problem) return B.showErr(err, problem);
    if (n1 !== n2) return B.showErr(err, 'The two new passwords do not match.');
    btn.disabled = true;
    try {
      var d = await ctx.db.doc('staff/' + adminKey).get();
      if (!d.exists || !(await B.checkSecret(cur, d.data()))) { btn.disabled = false; return B.showErr(err, 'Your current password is not right.'); }
      var sec = await B.makeSecret(n1);
      await ctx.db.doc('staff/' + adminKey).update({ salt: sec.salt, iter: sec.iter, hash: sec.hash });
      B.toast('Admin password changed'); e.target.reset();
    } catch (x) { B.showErr(err, 'That did not save.'); }
    btn.disabled = false;
  });
  $('#copyAddr').addEventListener('click', function () {
    var t = $('#addrText').textContent, btn = this;
    function done(ok) { btn.textContent = ok ? 'Copied' : 'Select and copy it'; setTimeout(function () { btn.textContent = 'Copy'; }, 2000); }
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(t).then(function () { done(true); }, function () { done(false); });
    else done(false);
  });

  /* ---------- render and data ---------- */
  function renderAll() {
    $('#landing').hidden = state.signedIn;
    $('#shell').hidden = !state.signedIn;
    B.bar.who(state.signedIn ? 'Admin' + (ctx && ctx.localMode ? ' · local' : '') : '');
    if (!state.signedIn) { renderLanding(); return; }
    var today = B.iso(new Date()), active = state.assignments.filter(function (a) { return a.start <= today && (!a.end || today <= a.end); }).length;
    $('#overview').textContent = state.staff.length + (state.staff.length === 1 ? ' facilitator' : ' facilitators') + ' · ' +
      state.cohorts.length + (state.cohorts.length === 1 ? ' cohort' : ' cohorts') + ' · ' + active + ' active ' + (active === 1 ? 'assignment' : 'assignments') + ' today';
    $('#addrText').textContent = facilitatorAddress();
    renderFacilitators(); renderCohorts(); renderAssignments();
  }
  function stopData() { state.unsubs.forEach(function (u) { try { u(); } catch (e) {} }); state.unsubs = []; }
  function startData() {
    stopData();
    var db = ctx.db;
    function fail() { B.toast('Some data could not load. Check that you are the owner of this page.'); }
    state.unsubs.push(db.collection('cohorts').onSnapshot(function (snap) {
      state.cohorts = snap.docs.map(function (d) { var x = d.data() || {}; return { id: d.id, name: str(x.name), createdAt: num(x.createdAt) }; }).sort(function (a, b) { return b.createdAt - a.createdAt; });
      if (!snap.metadata.fromCache) state.live.cohorts = true; renderAll();
    }, fail));
    state.unsubs.push(db.collection('staffinfo').onSnapshot(function (snap) {
      state.staff = snap.docs.map(function (d) { var x = d.data() || {}; return { id: d.id, name: str(x.name), facilitatorId: str(x.facilitatorId) }; });
      if (!snap.metadata.fromCache) state.live.staff = true; renderAll();
    }, fail));
    state.unsubs.push(db.collection('assignments').onSnapshot(function (snap) {
      state.assignments = snap.docs.map(function (d) { var x = d.data() || {}; return { id: d.id, staffKey: str(x.staffKey), cohortId: str(x.cohortId), start: str(x.start), end: str(x.end) }; });
      if (!snap.metadata.fromCache) state.live.assignments = true; renderAll();
    }, fail));
    state.unsubs.push(db.collection('tasks').onSnapshot(function (snap) {
      state.tasks = snap.docs.map(function (d) { return B.normTask(d.id, d.data()); });
      if (!snap.metadata.fromCache) state.live.tasks = true; renderAll();
    }, fail));
  }

  (async function init() {
    B.bar.onSignOut(function () { signOut('Signed out'); });
    $('#asgStart').value = B.iso(new Date());
    renderAll();
    ctx = await B.boot();
    renderAll();
  })();
};
