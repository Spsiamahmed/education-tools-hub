/* Education Tools Hub — shared calculation engines (vanilla JS, client-side only).
   Pure functions are exported for Node tests: module.exports = EDU (browser: window.EDU).
   Rules:
   - UGC 4.00 scale: A+ 4.00 (80-100), A 3.75 (75-79), A- 3.50 (70-74), B+ 3.25 (65-69),
     B 3.00 (60-64), B- 2.75 (55-59), C+ 2.50 (50-54), C 2.25 (45-49), D 2.00 (40-44), F 0.00 (0-39).
   - SSC/HSC 5.00 scale: A+ 5.00 (80-100), A 4.00 (70-79), A- 3.50 (60-69), B 3.00 (50-59),
     C 2.00 (40-49), D 1.00 (33-39), F 0.00 (0-32).
   - GPA (5.00) = (sum of main-subject grade points + 4th-subject bonus) / number of main subjects.
     4th-subject bonus = sum over 4th subjects of max(0, GP - 2.00). Final GPA capped at 5.00.
     Fail in ANY subject (main or 4th) => overall result F.
   - CGPA (4.00) = sum(credit x grade point) / sum(credit). Any F subject is flagged, never hidden.
*/
(function () {
  'use strict';

  var UGC_SCALE = [
    { grade: 'A+', gp: 4.00, min: 80, max: 100 },
    { grade: 'A',  gp: 3.75, min: 75, max: 79 },
    { grade: 'A-', gp: 3.50, min: 70, max: 74 },
    { grade: 'B+', gp: 3.25, min: 65, max: 69 },
    { grade: 'B',  gp: 3.00, min: 60, max: 64 },
    { grade: 'B-', gp: 2.75, min: 55, max: 59 },
    { grade: 'C+', gp: 2.50, min: 50, max: 54 },
    { grade: 'C',  gp: 2.25, min: 45, max: 49 },
    { grade: 'D',  gp: 2.00, min: 40, max: 44 },
    { grade: 'F',  gp: 0.00, min: 0,  max: 39 }
  ];

  var GPA5_SCALE = [
    { grade: 'A+', gp: 5.00, min: 80, max: 100 },
    { grade: 'A',  gp: 4.00, min: 70, max: 79 },
    { grade: 'A-', gp: 3.50, min: 60, max: 69 },
    { grade: 'B',  gp: 3.00, min: 50, max: 59 },
    { grade: 'C',  gp: 2.00, min: 40, max: 49 },
    { grade: 'D',  gp: 1.00, min: 33, max: 39 },
    { grade: 'F',  gp: 0.00, min: 0,  max: 32 }
  ];

  function clampNum(v, lo, hi) {
    if (isNaN(v)) return lo;
    return Math.max(lo, Math.min(hi, v));
  }

  function marksToGrade(marks, scale) {
    var m = clampNum(Number(marks), 0, 100);
    for (var i = 0; i < scale.length; i++) {
      if (m >= scale[i].min && m <= scale[i].max) return scale[i];
    }
    return scale[scale.length - 1];
  }

  function gradeToPoint(grade, scale) {
    var g = String(grade || '').trim().toUpperCase();
    for (var i = 0; i < scale.length; i++) {
      if (scale[i].grade === g) return scale[i].gp;
    }
    return null;
  }

  function round2(n) { return Math.round(n * 100) / 100; }

  /* --- UGC CGPA: rows = [{credit, gp}] --- */
  function computeCGPA(rows) {
    var totalCredit = 0, totalPoints = 0, hasF = false, valid = 0;
    rows.forEach(function (r) {
      var c = Number(r.credit), g = Number(r.gp);
      if (!(c > 0) || isNaN(g)) return;
      valid++;
      totalCredit += c;
      totalPoints += c * g;
      if (g === 0) hasF = true;
    });
    if (totalCredit === 0) return { cgpa: 0, totalCredit: 0, totalPoints: 0, hasF: hasF, valid: valid };
    return { cgpa: round2(totalPoints / totalCredit), totalCredit: round2(totalCredit),
             totalPoints: round2(totalPoints), hasF: hasF, valid: valid };
  }

  /* --- GPA 5.00: subjects = [{gp, isFourth}] --- */
  function fourthBonus(subjects) {
    var b = 0;
    subjects.forEach(function (s) {
      if (s.isFourth && Number(s.gp) > 2) b += Number(s.gp) - 2;
    });
    return round2(b);
  }

  function computeGPA5(subjects) {
    var main = subjects.filter(function (s) { return !s.isFourth; });
    var mainSum = 0, failed = false;
    main.forEach(function (s) {
      var g = Number(s.gp);
      if (isNaN(g)) return;
      mainSum += g;
      if (g === 0) failed = true;
    });
    subjects.forEach(function (s) {
      if (s.isFourth && Number(s.gp) === 0) failed = true;
    });
    var bonus = fourthBonus(subjects);
    if (main.length === 0) {
      return { gpa: 0, bonus: bonus, mainCount: 0, failed: failed, grade: '—' };
    }
    var gpa = round2(Math.min(5, (mainSum + bonus) / main.length));
    return { gpa: gpa, bonus: bonus, mainCount: main.length, failed: failed,
             grade: failed ? 'F' : gpa5GradeName(gpa) };
  }

  function gpa5GradeName(gpa) {
    if (gpa >= 5) return 'A+';
    if (gpa >= 4) return 'A';
    if (gpa >= 3.5) return 'A-';
    if (gpa >= 3) return 'B';
    if (gpa >= 2) return 'C';
    if (gpa >= 1) return 'D';
    return 'F';
  }

  function ugcGradeName(cgpa) {
    if (cgpa >= 4) return 'A+';
    if (cgpa >= 3.75) return 'A';
    if (cgpa >= 3.5) return 'A-';
    if (cgpa >= 3.25) return 'B+';
    if (cgpa >= 3) return 'B';
    if (cgpa >= 2.75) return 'B-';
    if (cgpa >= 2.5) return 'C+';
    if (cgpa >= 2.25) return 'C';
    if (cgpa >= 2) return 'D';
    return 'F';
  }

  /* --- Conversions --- */
  function cgpaToPercentage(cgpa, scale) {
    var s = scale === 5 ? 5 : 4;
    return round2(clampNum(Number(cgpa), 0, s) * (100 / s));
  }
  function percentageToCgpa(pct, scale) {
    var s = scale === 5 ? 5 : 4;
    return round2(Math.min(s, clampNum(Number(pct), 0, 100) / (100 / s)));
  }

  /* --- Target CGPA: required GP in remaining credits --- */
  function targetRequired(currentCgpa, earnedCredits, targetCgpa, totalCredits) {
    var earned = Number(currentCgpa) * Number(earnedCredits);
    var remaining = Number(totalCredits) - Number(earnedCredits);
    if (remaining <= 0) return { required: null, achievable: false, reason: 'remaining' };
    var required = round2((Number(targetCgpa) * Number(totalCredits) - earned) / remaining);
    var minGrade = required <= 2 ? 'D (2.00)' : required <= 2.25 ? 'C (2.25)' :
      required <= 2.5 ? 'C+ (2.50)' : required <= 2.75 ? 'B- (2.75)' :
      required <= 3 ? 'B (3.00)' : required <= 3.25 ? 'B+ (3.25)' :
      required <= 3.5 ? 'A- (3.50)' : required <= 3.75 ? 'A (3.75)' : 'A+ (4.00)';
    return { required: required, achievable: required <= 4, minGrade: minGrade, remaining: remaining };
  }

  var EDU = {
    UGC_SCALE: UGC_SCALE, GPA5_SCALE: GPA5_SCALE,
    marksToGrade: marksToGrade, gradeToPoint: gradeToPoint,
    computeCGPA: computeCGPA, computeGPA5: computeGPA5, fourthBonus: fourthBonus,
    gpa5GradeName: gpa5GradeName, ugcGradeName: ugcGradeName,
    cgpaToPercentage: cgpaToPercentage, percentageToCgpa: percentageToCgpa,
    targetRequired: targetRequired, round2: round2, clampNum: clampNum
  };

  /* ============ DOM wiring (browser only) ============ */
  function $(id) { return document.getElementById(id); }
  function on(id, ev, fn) { var el = $(id); if (el) el.addEventListener(ev, fn); }
  function gradeOptions(scale, selected) {
    return scale.map(function (g) {
      return '<option value="' + g.gp + '"' + (String(g.gp) === String(selected) ? ' selected' : '') +
        '>' + g.grade + ' (' + g.gp.toFixed(2) + ')</option>';
    }).join('');
  }
  function marksOptions() {
    return '<option value="marks">নম্বর দিয়ে</option><option value="grade">গ্রেড দিয়ে</option><option value="gp">সরাসরি পয়েন্ট</option>';
  }
  function parseRowInput(row, scale) {
    var mode = row.querySelector('.mode-sel').value;
    if (mode === 'marks') {
      var m = Number(row.querySelector('.marks-in').value);
      if (isNaN(m)) return null;
      return marksToGrade(m, scale).gp;
    }
    if (mode === 'grade') {
      return Number(row.querySelector('.grade-sel').value);
    }
    var gp = Number(row.querySelector('.gp-in').value);
    return isNaN(gp) ? null : gp;
  }

  function wireCGPA(prefix) {
    var list = $(prefix + '-rows'), addBtn = $(prefix + '-add'),
        resBox = $(prefix + '-result');
    if (!list) return;
    function addRow(name, credit, gp) {
      var row = document.createElement('div');
      row.className = 'cgpa-row';
      row.innerHTML =
        '<input type="text" class="name-in" placeholder="বিষয়ের নাম" value="' + (name || '') + '">' +
        '<input type="number" class="credit-in" min="0" step="0.5" placeholder="ক্রেডিট" value="' + (credit || '') + '">' +
        '<select class="grade-sel">' + gradeOptions(UGC_SCALE, gp) + '</select>' +
        '<button type="button" class="row-del" title="বাদ দিন">&times;</button>';
      row.querySelector('.row-del').addEventListener('click', function () { row.remove(); calc(); });
      row.querySelectorAll('input,select').forEach(function (el) { el.addEventListener('input', calc); el.addEventListener('change', calc); });
      list.appendChild(row);
    }
    function calc() {
      var rows = [];
      list.querySelectorAll('.cgpa-row').forEach(function (row) {
        var c = Number(row.querySelector('.credit-in').value);
        var g = Number(row.querySelector('.grade-sel').value);
        if (c > 0 && !isNaN(g)) rows.push({ credit: c, gp: g });
      });
      var r = computeCGPA(rows);
      if (!resBox) return;
      if (rows.length === 0) {
        resBox.innerHTML = '<p class="muted">বিষয় যোগ করুন — উপরে ক্রেডিট ও গ্রেড দিন।</p>';
        return;
      }
      resBox.innerHTML =
        '<div class="res-big">' + r.cgpa.toFixed(2) + '</div>' +
        '<p>গ্রেড: <strong>' + ugcGradeName(r.cgpa) + '</strong> &nbsp;|&nbsp; মোট ক্রেডিট: <strong>' + r.totalCredit + '</strong> &nbsp;|&nbsp; মোট গ্রেড পয়েন্ট: <strong>' + r.totalPoints.toFixed(2) + '</strong></p>' +
        (r.hasF ? '<p class="warn">সতর্কতা: একটি বিষয়ে F আছে — F থাকলে সেমিস্টারের ফলাফল F ধরা হয়।</p>' : '');
    }
    if (addBtn) addBtn.addEventListener('click', function () { addRow('', '', 4); calc(); });
    var clearBtn = $(prefix + '-clear');
    if (clearBtn) clearBtn.addEventListener('click', function () { list.innerHTML = ''; addRow('', '', 4); addRow('', '', 4); addRow('', '', 4); calc(); });
    addRow('গণিত', 3, 4); addRow('পদার্থবিজ্ঞান', 3, 3.75); addRow('রসায়ন', 3, 3.5);
    calc();
  }

  function wireOverall(prefix) {
    var list = $(prefix + '-rows'), addBtn = $(prefix + '-add'), resBox = $(prefix + '-result');
    if (!list) return;
    function addRow(gpa, credits) {
      var row = document.createElement('div');
      row.className = 'cgpa-row';
      row.innerHTML =
        '<input type="text" class="name-in" placeholder="সেমিস্টারের নাম" value="">' +
        '<input type="number" class="gpa-in" min="0" max="4" step="0.01" placeholder="GPA" value="' + (gpa === undefined ? '' : gpa) + '">' +
        '<input type="number" class="credit-in" min="0" step="0.5" placeholder="ক্রেডিট" value="' + (credits === undefined ? '' : credits) + '">' +
        '<button type="button" class="row-del" title="বাদ দিন">&times;</button>';
      row.querySelector('.row-del').addEventListener('click', function () { row.remove(); calc(); });
      row.querySelectorAll('input').forEach(function (el) { el.addEventListener('input', calc); });
      list.appendChild(row);
    }
    function calc() {
      var rows = [];
      list.querySelectorAll('.cgpa-row').forEach(function (row) {
        var g = Number(row.querySelector('.gpa-in').value);
        var c = Number(row.querySelector('.credit-in').value);
        if (!isNaN(g) && c > 0) rows.push({ credit: c, gp: g });
      });
      var r = computeCGPA(rows);
      if (!resBox) return;
      if (rows.length === 0) {
        resBox.innerHTML = '<p class="muted">সেমিস্টার যোগ করুন — প্রতিটি সেমিস্টারের GPA ও মোট ক্রেডিট দিন।</p>';
        return;
      }
      resBox.innerHTML =
        '<div class="res-big">' + r.cgpa.toFixed(2) + '</div>' +
        '<p>মোট সেমিস্টার: <strong>' + rows.length + '</strong> &nbsp;|&nbsp; মোট ক্রেডিট: <strong>' + r.totalCredit + '</strong></p>';
    }
    if (addBtn) addBtn.addEventListener('click', function () { addRow('', ''); calc(); });
    addRow('', ''); addRow('', '');
    calc();
  }

  function wireGPA5(prefix, presets) {
    var groupSel = $(prefix + '-group'), loadBtn = $(prefix + '-load'),
        list = $(prefix + '-rows'), addBtn = $(prefix + '-add'),
        resBox = $(prefix + '-result'), bonusBox = $(prefix + '-bonus');
    if (!list) return;
    function addRow(name, isFourth) {
      var row = document.createElement('div');
      row.className = 'subj-row';
      row.innerHTML =
        '<input type="text" class="name-in" placeholder="বিষয়ের নাম" value="' + (name || '') + '">' +
        '<select class="mode-sel">' + marksOptions() + '</select>' +
        '<input type="number" class="marks-in" min="0" max="100" placeholder="নম্বর (০–১০০)">' +
        '<select class="grade-sel" style="display:none">' + gradeOptions(GPA5_SCALE, 5) + '</select>' +
        '<input type="number" class="gp-in" min="0" max="5" step="0.25" placeholder="পয়েন্ট" style="display:none">' +
        '<label class="fourth-check"><input type="checkbox" class="fourth-in"' + (isFourth ? ' checked' : '') + '> ৪র্থ বিষয়</label>' +
        '<button type="button" class="row-del" title="বাদ দিন">&times;</button>';
      wireRow(row);
      list.appendChild(row);
    }
    function wireRow(row) {
      var mode = row.querySelector('.mode-sel');
      function syncMode() {
        var m = mode.value;
        row.querySelector('.marks-in').style.display = m === 'marks' ? '' : 'none';
        row.querySelector('.grade-sel').style.display = m === 'grade' ? '' : 'none';
        row.querySelector('.gp-in').style.display = m === 'gp' ? '' : 'none';
      }
      mode.addEventListener('change', function () { syncMode(); calc(); });
      row.querySelector('.row-del').addEventListener('click', function () { row.remove(); calc(); });
      row.querySelectorAll('input,select').forEach(function (el) { el.addEventListener('input', calc); el.addEventListener('change', calc); });
      row.querySelector('.fourth-in').addEventListener('change', function () {
        /* Multiple 4th subjects allowed: HSC 4th subject has two papers. */
        calc();
      });
      syncMode();
    }
    function calc() {
      var subjects = [];
      list.querySelectorAll('.subj-row').forEach(function (row) {
        var gp = parseRowInput(row, GPA5_SCALE);
        if (gp === null) return;
        subjects.push({ gp: gp, isFourth: row.querySelector('.fourth-in').checked });
      });
      var r = computeGPA5(subjects);
      if (resBox) {
        if (subjects.length === 0) {
          resBox.innerHTML = '<p class="muted">বিষয় যোগ করুন — নম্বর, গ্রেড বা পয়েন্ট দিন।</p>';
        } else if (r.failed) {
          resBox.innerHTML = '<div class="res-big">F</div><p class="warn">কোনো একটি বিষয়ে ফেল (F) থাকায় সামগ্রিক ফলাফল F।</p><p>৪র্থ বিষয়ের বোনাস: <strong>+' + r.bonus.toFixed(2) + '</strong> &nbsp;|&nbsp; মূল বিষয়: <strong>' + r.mainCount + 'টি</strong></p>';
        } else {
          resBox.innerHTML =
            '<div class="res-big">' + r.gpa.toFixed(2) + '</div>' +
            '<p>গ্রেড: <strong>' + r.grade + '</strong> &nbsp;|&nbsp; মূল বিষয়: <strong>' + r.mainCount + 'টি</strong> &nbsp;|&nbsp; ৪র্থ বিষয়ের বোনাস: <strong>+' + r.bonus.toFixed(2) + '</strong></p>';
        }
      }
      if (bonusBox) {
        var main = subjects.filter(function (s) { return !s.isFourth; });
        var base = main.length ? round2(main.reduce(function (a, s) { return a + Number(s.gp); }, 0) / main.length) : 0;
        bonusBox.innerHTML = main.length
          ? '<p>৪র্থ বিষয় ছাড়া GPA: <strong>' + base.toFixed(2) + '</strong> &nbsp;→&nbsp; বোনাসসহ চূড়ান্ত GPA: <strong>' + (r.failed ? 'F' : r.gpa.toFixed(2)) + '</strong></p>'
          : '';
      }
    }
    if (loadBtn && groupSel) loadBtn.addEventListener('click', function () {
      var preset = presets[groupSel.value];
      if (!preset) return;
      list.innerHTML = '';
      preset.forEach(function (s) { addRow(s.name, s.isFourth); });
      calc();
    });
    if (addBtn) addBtn.addEventListener('click', function () { addRow('', false); calc(); });
    if (groupSel && presets[groupSel.value]) {
      presets[groupSel.value].forEach(function (s) { addRow(s.name, s.isFourth); });
    }
    calc();
  }

  function wireConvert(prefix, fromScale) {
    var input = $(prefix + '-in'), scaleSel = $(prefix + '-scale'), resBox = $(prefix + '-result');
    if (!input || !resBox) return;
    function calc() {
      var v = Number(input.value);
      var scale = scaleSel ? Number(scaleSel.value) : fromScale;
      if (isNaN(v)) { resBox.innerHTML = '<p class="muted">মান দিন।</p>'; return; }
      if (fromScale === 4) {
        var pct = cgpaToPercentage(v, scale);
        resBox.innerHTML = '<div class="res-big">' + pct.toFixed(2) + '%</div><p>' + scale.toFixed(2) + ' স্কেলে CGPA ' + clampNum(v, 0, scale).toFixed(2) + ' = <strong>' + pct.toFixed(2) + '%</strong></p><p class="muted small">মানসম্মত রূপান্তর: শতকরা = CGPA × ' + (100 / scale) + '। কোনো কোনো বিশ্ববিদ্যালয় নিজস্ব সূত্র ব্যবহার করে — চূড়ান্ত হিসাবের জন্য বিভাগের নিয়ম মিলিয়ে নিন।</p>';
      } else {
        var cg = percentageToCgpa(v, scale);
        resBox.innerHTML = '<div class="res-big">' + cg.toFixed(2) + '</div><p>' + clampNum(v, 0, 100).toFixed(2) + '% = ' + scale.toFixed(2) + ' স্কেলে CGPA <strong>' + cg.toFixed(2) + '</strong></p><p class="muted small">মানসম্মত রূপান্তর: CGPA = শতকরা ÷ ' + (100 / scale) + '। কোনো কোনো বিশ্ববিদ্যালয় নিজস্ব সূত্র ব্যবহার করে।</p>';
      }
    }
    input.addEventListener('input', calc);
    if (scaleSel) scaleSel.addEventListener('change', calc);
    calc();
  }

  function wireTarget() {
    var cur = $('target-current'), earned = $('target-earned'),
        tgt = $('target-want'), total = $('target-total'),
        resBox = $('target-result');
    if (!cur || !resBox) return;
    function calc() {
      var c = Number(cur.value), e = Number(earned.value),
          t = Number(tgt.value), tot = Number(total.value);
      if ([c, e, t, tot].some(isNaN) || tot <= e || e < 0) {
        resBox.innerHTML = '<p class="muted">সব ঘর পূরণ করুন — মোট ক্রেডিট অর্জিত ক্রেডিটের চেয়ে বেশি হতে হবে।</p>';
        return;
      }
      var r = targetRequired(c, e, t, tot);
      if (r.required === null) { resBox.innerHTML = '<p class="warn">বাকি ক্রেডিট নেই।</p>'; return; }
      resBox.innerHTML = r.achievable
        ? '<div class="res-big">' + r.required.toFixed(2) + '</div><p>বাকি <strong>' + r.remaining + '</strong> ক্রেডিটে গড়ে <strong>' + r.required.toFixed(2) + '</strong> GPA লাগবে — কমপক্ষে <strong>' + r.minGrade + '</strong> গ্রেড।</p><p class="ok">লক্ষ্য অর্জন সম্ভব (৪.০০-এর মধ্যে)।</p>'
        : '<div class="res-big">' + r.required.toFixed(2) + '</div><p class="warn">এই লক্ষ্য অর্জন সম্ভব নয় — বাকি ' + r.remaining + ' ক্রেডিটে গড়ে ' + r.required.toFixed(2) + ' GPA লাগবে, যা ৪.০০ স্কেলের বেশি।</p><p>লক্ষ্য CGPA কিছুটা কমান, অথবা মোট ক্রেডিট বাড়িয়ে দেখুন।</p>';
    }
    [cur, earned, tgt, total].forEach(function (el) { el.addEventListener('input', calc); });
    calc();
  }

  EDU.wireCGPA = wireCGPA; EDU.wireOverall = wireOverall; EDU.wireGPA5 = wireGPA5;
  EDU.wireConvert = wireConvert; EDU.wireTarget = wireTarget;
  EDU.gradeOptions = gradeOptions; EDU.marksOptions = marksOptions;

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = EDU;
  } else if (typeof window !== 'undefined') {
    window.EDU = EDU;
  }

  if (typeof document !== 'undefined') {
    document.addEventListener('DOMContentLoaded', function () {
      document.querySelectorAll('.faq-item button').forEach(function (btn) {
        btn.addEventListener('click', function () { btn.parentElement.classList.toggle('open'); });
      });
      var menuBtn = document.getElementById('menuBtn');
      var nav = document.getElementById('mainNav');
      if (menuBtn && nav) menuBtn.addEventListener('click', function () { nav.classList.toggle('open'); });
      var search = document.getElementById('toolSearch');
      if (search) {
        search.addEventListener('input', function () {
          var q = search.value.trim().toLowerCase();
          document.querySelectorAll('[data-tool-name]').forEach(function (card) {
            card.style.display = !q || card.getAttribute('data-tool-name').toLowerCase().indexOf(q) !== -1 ? '' : 'none';
          });
        });
      }
    });
  }
})();
