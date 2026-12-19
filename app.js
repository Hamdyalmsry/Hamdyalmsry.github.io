(function () {
  var KEY = 'hmcourse_v1', TOTAL = 6;
  function st() {
    try {
      var s = JSON.parse(localStorage.getItem(KEY) || '{}') || {};
      s.levels = s.levels || {};
      return s;
    } catch (e) { return { levels: {} }; }
  }
  function save(s) { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) {} }
  function passed(s, n) { return !!(s.levels[n] && s.levels[n].passed); }
  function unlocked(s, n) { return n === 1 || passed(s, n - 1); }
  function countPassed(s) { var c = 0; for (var i = 1; i <= TOTAL; i++) { if (passed(s, i)) c++; } return c; }

  function paint() {
    var s = st(), n = countPassed(s);
    var bar = document.getElementById('pbar');
    if (bar) bar.style.width = Math.round(n / TOTAL * 100) + '%';
    var lab = document.getElementById('plabel');
    if (lab) lab.textContent = n + ' من ' + TOTAL + ' مستويات خلصت';
    var nodes = document.querySelectorAll('[data-lvl]');
    for (var i = 0; i < nodes.length; i++) {
      var a = nodes[i], lv = parseInt(a.getAttribute('data-lvl'), 10);
      var b = a.querySelector('[data-state]');
      a.className = a.className.replace(/\b(done|open|locked)\b/g, '').replace(/\s+/g, ' ');
      if (passed(s, lv)) {
        a.className += ' done';
        if (b) { b.textContent = 'خلصان ✓'; b.className = 'badge live'; }
      } else if (unlocked(s, lv)) {
        a.className += ' open';
        if (b) { b.textContent = 'مفتوح'; b.className = 'badge live'; }
      } else {
        a.className += ' locked';
        if (b) { b.textContent = 'مقفول'; b.className = 'badge soon'; }
      }
    }
    var cert = document.getElementById('certstate');
    if (cert) {
      cert.textContent = n === TOTAL ? 'كل المستويات خلصت ✓' : ('فاضل ' + (TOTAL - n) + ' مستويات على الشهادة');
    }
    var finalCard = document.querySelector('[data-final-lvl]');
    if (finalCard) {
      var finalState = finalCard.querySelector('[data-final-state]');
      if (passed(s, 'final')) {
        finalCard.className = finalCard.className.replace(/\blocked\b/g, '') + ' done';
        if (finalState) { finalState.textContent = 'خلصان ✓'; finalState.className = 'badge live'; }
      } else if (n === TOTAL) {
        finalCard.className = finalCard.className.replace(/\blocked\b/g, '') + ' open';
        if (finalState) { finalState.textContent = 'مفتوح'; finalState.className = 'badge live'; }
      } else {
        finalCard.className = finalCard.className.replace(/\bdone|open\b/g, '').replace(/\s+/g, ' ') + ' blocked';
        if (finalState) { finalState.textContent = 'مقفول'; finalState.className = 'badge soon'; }
      }
    }
  }

  function lockQuiz(form, lvl) {
    var box = document.getElementById('lockbox');
    if (box) box.hidden = false;
    form.hidden = true;
    var head = document.getElementById('quizhead');
    if (head) head.hidden = true;
  }

  var form = document.getElementById('quiz');
  if (form) {
    var isFinal = form.getAttribute('data-final') === '1';
    var lvl = isFinal ? 'final' : parseInt(form.getAttribute('data-level'), 10);
    var passMark = parseInt(form.getAttribute('data-pass') || '5', 10);
    var allowed = isFinal ? countPassed(st()) === TOTAL : unlocked(st(), lvl);
    if (!allowed) lockQuiz(form, lvl);
    else {
      var optionGroups = form.querySelectorAll('.answers');
      for (var g = 0; g < optionGroups.length; g++) {
        var options = optionGroups[g].querySelectorAll('label'), shuffled = [];
        for (var o = 0; o < options.length; o++) shuffled.push(options[o]);
        for (var j = shuffled.length - 1; j > 0; j--) {
          var k = Math.floor(Math.random() * (j + 1)), temp = shuffled[j];
          shuffled[j] = shuffled[k];
          shuffled[k] = temp;
        }
        for (var p = 0; p < shuffled.length; p++) optionGroups[g].appendChild(shuffled[p]);
      }
    }
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var qs = form.querySelectorAll('.q'), score = 0, blank = 0, wrong = [];
      for (var i = 0; i < qs.length; i++) {
        var q = qs[i], ans = parseInt(q.getAttribute('data-a'), 10);
        var sel = q.querySelector('input[type=radio]:checked');
        var why = q.querySelector('.why');
        q.className = q.className.replace(/\b(right|wrong)\b/g, '');
        if (why) why.hidden = false;
        var labels = q.querySelectorAll('label');
        for (var k = 0; k < labels.length; k++) {
          labels[k].className = labels[k].className.replace(/\b(ok|bad)\b/g, '');
          var inp = labels[k].querySelector('input');
          if (!inp) continue;
          if (parseInt(inp.value, 10) === ans) labels[k].className += ' ok';
          else if (inp.checked) labels[k].className += ' bad';
          inp.disabled = true;
        }
        if (!sel) { blank++; wrong.push(i + 1); q.className += ' wrong'; continue; }
        if (parseInt(sel.value, 10) === ans) { score++; q.className += ' right'; }
        else { wrong.push(i + 1); q.className += ' wrong'; }
      }
      var s = st(), prev = s.levels[lvl] || {}, ok = score >= passMark;
      if (ok || prev.passed) s.levels[lvl] = { passed: true, score: Math.max(score, prev.score || 0), total: qs.length, date: new Date().toISOString() };
      else s.levels[lvl] = { passed: false, score: score, total: qs.length, date: new Date().toISOString() };
      save(s);
      paint();
      var res = document.getElementById('result');
      if (res) {
        res.hidden = false;
        res.className = 'result ' + (ok ? 'pass' : 'fail');
        var requirement = isFinal ? 'تفتح الشهادة' : 'تعدّي المستوى';
        var msg = ok ? ('نجحت ✓ جبت ' + score + ' من ' + qs.length + '.') : ('جبت ' + score + ' من ' + qs.length + '. محتاج ' + passMark + ' على الأقل عشان ' + requirement + '.');
        if (blank) msg += ' وفيه ' + blank + ' سؤال من غير اختيار.';
        var review = wrong.length
          ? '<p class="review-questions">راجع الأسئلة: ' + wrong.map(function (n) { return '<a href="#question-' + n + '">سؤال ' + n + '</a>'; }).join('، ') + '</p>'
          : '<p class="review-questions">ممتاز، كل إجاباتك صحيحة.</p>';
        res.innerHTML = '<b>' + msg + '</b>' + review;
      }
      var nx = document.getElementById('nextlvl');
      if (nx && (ok || prev.passed)) nx.hidden = false;
      var certificateLink = document.getElementById('certificateLink');
      if (certificateLink && isFinal && (ok || prev.passed)) certificateLink.hidden = false;
      var rt = document.getElementById('retry');
      if (rt) rt.hidden = ok || prev.passed;
      var btn = document.getElementById('submitq');
      if (btn) btn.hidden = true;
      res.scrollIntoView({ behavior: 'smooth', block: 'center' });
    });
    var retry = document.getElementById('retry');
    if (retry) retry.addEventListener('click', function () {
      var qs = form.querySelectorAll('.q');
      for (var i = 0; i < qs.length; i++) {
        qs[i].className = qs[i].className.replace(/\b(right|wrong)\b/g, '');
        var why = qs[i].querySelector('.why');
        if (why) why.hidden = true;
        var inputs = qs[i].querySelectorAll('input');
        for (var j = 0; j < inputs.length; j++) { inputs[j].disabled = false; inputs[j].checked = false; }
        var labels = qs[i].querySelectorAll('label');
        for (var m = 0; m < labels.length; m++) labels[m].className = labels[m].className.replace(/\b(ok|bad)\b/g, '');
      }
      var res = document.getElementById('result');
      if (res) res.hidden = true;
      retry.hidden = true;
      var btn = document.getElementById('submitq');
      if (btn) btn.hidden = false;
      form.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  }

  var area = document.getElementById('certArea');
  if (area) {
    var s = st(), n = countPassed(s);
    var finalPassed = passed(s, 'final');
    var gate = document.getElementById('certgate'), body = document.getElementById('certbody');
    if (n < TOTAL || !finalPassed) { if (gate) gate.hidden = false; if (body) body.hidden = true; }
    else { if (gate) gate.hidden = true; if (body) body.hidden = false; }
    var nf = document.getElementById('nameform');
    var nm = document.getElementById('cname');
    var out = document.getElementById('outname');
    var date = document.getElementById('cdate');
    var cert = document.getElementById('cert');
    var saved = '';
    try { saved = localStorage.getItem(KEY + '_name') || ''; } catch (e) {}
    if (nm && saved) nm.value = saved;
    function show() {
      var v = nm ? nm.value.replace(/\s+/g, ' ').trim() : '';
      if (!v) { if (nm) nm.focus(); return; }
      try { localStorage.setItem(KEY + '_name', v); } catch (e) {}
      if (out) out.textContent = v;
      if (date) date.textContent = new Date().toLocaleDateString('ar-EG', { year: 'numeric', month: 'long', day: 'numeric' });
      if (cert) cert.hidden = false;
    }
    if (nf) nf.addEventListener('submit', function (e) { e.preventDefault(); show(); });
    if (saved) show();
    var pr = document.getElementById('printcert');
    if (pr) pr.addEventListener('click', function () { window.print(); });
  }

  var reset = document.getElementById('reset');
  if (reset) reset.addEventListener('click', function (e) {
    e.preventDefault();
    if (!window.confirm('هتمسح تقدمك في الكورس كله من المتصفح ده. متأكد؟')) return;
    try { localStorage.removeItem(KEY); } catch (er) {}
    location.reload();
  });

  document.addEventListener('click', function (e) {
    var preview = e.target.closest('.video-preview[data-video-id]');
    if (!preview) return;
    e.preventDefault();
    var frame = document.createElement('iframe');
    frame.className = 'video-frame';
    frame.title = preview.getAttribute('data-video-title') || 'فيديو';
    frame.loading = 'lazy';
    frame.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';
    frame.allowFullscreen = true;
    frame.referrerPolicy = 'strict-origin-when-cross-origin';
    frame.src = 'https://www.youtube-nocookie.com/embed/' +
      encodeURIComponent(preview.getAttribute('data-video-id')) + '?autoplay=1';
    preview.replaceWith(frame);
  });

  paint();
})();
