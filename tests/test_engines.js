/* Education Tools Hub — engine tests (Node).
   Tests the ACTUAL shipped engine in ../assets/js/calc.js against known answers.
   Run: node tests/test_engines.js
*/
const EDU = require('../assets/js/calc.js');
const assert = require('assert');
let pass = 0;
function check(name, fn) {
  try { fn(); pass++; console.log('PASS:', name); }
  catch (e) { console.log('FAIL:', name, '-', e.message); process.exitCode = 1; }
}
const eq = (a, b) => assert.strictEqual(a, b);

// UGC example from BD CGPA Calculator: 3x4.00 + 3x3.75 + 3x3.50 = 33.75 / 9 = 3.75
check('UGC example 3.75', () => {
  const r = EDU.computeCGPA([{ credit: 3, gp: 4 }, { credit: 3, gp: 3.75 }, { credit: 3, gp: 3.5 }]);
  eq(r.cgpa, 3.75); eq(r.totalCredit, 9); eq(r.totalPoints, 33.75); eq(r.hasF, false);
});

// SSC example from the live SSC site: main 46.50 + bonus 3.00 = 49.50 / 11 = 4.50
check('SSC example 4.50', () => {
  const main = [5, 5, 4, 4, 4.5, 4, 4, 4, 4, 4, 4]; // sums to 46.50
  const subjects = main.map(gp => ({ gp, isFourth: false }));
  subjects.push({ gp: 5, isFourth: true });
  const r = EDU.computeGPA5(subjects);
  eq(r.gpa, 4.5); eq(r.bonus, 3); eq(r.mainCount, 11); eq(r.failed, false); eq(r.grade, 'A');
});

// 4th-subject bonus table
check('4th bonus: A (4.00) -> +2.00', () => eq(EDU.fourthBonus([{ gp: 4, isFourth: true }]), 2));
check('4th bonus: A- (3.50) -> +1.50', () => eq(EDU.fourthBonus([{ gp: 3.5, isFourth: true }]), 1.5));
check('4th bonus: C (2.00) -> +0.00', () => eq(EDU.fourthBonus([{ gp: 2, isFourth: true }]), 0));
check('4th bonus: D (1.00) -> +0.00', () => eq(EDU.fourthBonus([{ gp: 1, isFourth: true }]), 0));
check('4th bonus: HSC two papers A + A+ -> +5.00', () => eq(EDU.fourthBonus([{ gp: 4, isFourth: true }, { gp: 5, isFourth: true }]), 5));

// GPA cap at 5.00
check('GPA capped at 5.00', () => {
  const subjects = Array.from({ length: 11 }, () => ({ gp: 5, isFourth: false }));
  subjects.push({ gp: 5, isFourth: true });
  eq(EDU.computeGPA5(subjects).gpa, 5);
});

// Fail rule: F in a MAIN subject -> overall F; F in 4th subject -> 0 bonus, NOT fail
check('Fail: F in a main subject -> overall F', () => {
  const subjects = [{ gp: 5, isFourth: false }, { gp: 0, isFourth: false }];
  const r = EDU.computeGPA5(subjects);
  eq(r.failed, true); eq(r.grade, 'F');
});
check('Fail: F in 4th subject -> NOT overall F (0 bonus)', () => {
  const subjects = [{ gp: 5, isFourth: false }, { gp: 0, isFourth: true }];
  const r = EDU.computeGPA5(subjects);
  eq(r.failed, false); eq(r.gpa, 5); eq(r.grade, 'A+');
});
check('Fail: mains 46.50 + 4th F -> GPA 4.23, not failed', () => {
  const subjects = [5, 5, 5, 5, 5, 5, 4, 4, 3.5, 3, 2].map(gp => ({ gp, isFourth: false }));
  subjects.push({ gp: 0, isFourth: true });
  const r = EDU.computeGPA5(subjects);
  eq(r.failed, false); eq(r.gpa, 4.23); eq(r.grade, 'A');
});
check('Fail: F subject flagged in CGPA', () => {
  const r = EDU.computeCGPA([{ credit: 3, gp: 4 }, { credit: 3, gp: 0 }]);
  eq(r.hasF, true); eq(r.cgpa, 2);
});

// Marks -> grade (5.00 scale)
check('Marks->grade 5.00: 80 A+, 75 A, 65 A-, 55 B, 45 C, 35 D, 20 F', () => {
  const S = EDU.GPA5_SCALE;
  eq(EDU.marksToGrade(80, S).grade, 'A+');
  eq(EDU.marksToGrade(75, S).grade, 'A');
  eq(EDU.marksToGrade(65, S).grade, 'A-');
  eq(EDU.marksToGrade(55, S).grade, 'B');
  eq(EDU.marksToGrade(45, S).grade, 'C');
  eq(EDU.marksToGrade(35, S).grade, 'D');
  eq(EDU.marksToGrade(20, S).grade, 'F');
});
check('Marks->grade UGC: 80 A+, 77 A, 72 A-, 67 B+, 62 B, 57 B-, 52 C+, 47 C, 42 D, 30 F', () => {
  const S = EDU.UGC_SCALE;
  eq(EDU.marksToGrade(80, S).grade, 'A+');
  eq(EDU.marksToGrade(77, S).grade, 'A');
  eq(EDU.marksToGrade(72, S).grade, 'A-');
  eq(EDU.marksToGrade(67, S).grade, 'B+');
  eq(EDU.marksToGrade(62, S).grade, 'B');
  eq(EDU.marksToGrade(57, S).grade, 'B-');
  eq(EDU.marksToGrade(52, S).grade, 'C+');
  eq(EDU.marksToGrade(47, S).grade, 'C');
  eq(EDU.marksToGrade(42, S).grade, 'D');
  eq(EDU.marksToGrade(30, S).grade, 'F');
});

// Conversions
check('CGPA->%: 3.75 -> 93.75% (4.00 scale)', () => eq(EDU.cgpaToPercentage(3.75, 4), 93.75));
check('CGPA->%: 4.00 -> 100%', () => eq(EDU.cgpaToPercentage(4, 4), 100));
check('CGPA->%: 5.00 scale 4.50 -> 90%', () => eq(EDU.cgpaToPercentage(4.5, 5), 90));
check('%->CGPA: 80% -> 3.20 (4.00 scale)', () => eq(EDU.percentageToCgpa(80, 4), 3.2));
check('%->CGPA: capped at 4.00', () => eq(EDU.percentageToCgpa(100, 4), 4));
check('%->GPA: 90% -> 4.50 (5.00 scale)', () => eq(EDU.percentageToCgpa(90, 5), 4.5));

// Target CGPA: (3.75x90 - 3.50x60) / 30 = 4.25 -> impossible
check('Target CGPA 4.25 -> impossible', () => {
  const r = EDU.targetRequired(3.5, 60, 3.75, 90);
  eq(r.required, 4.25); eq(r.achievable, false);
});
check('Target CGPA achievable case', () => {
  const r = EDU.targetRequired(3.0, 60, 3.2, 90);
  eq(r.required, 3.6); eq(r.achievable, true); eq(r.minGrade, 'A (3.75)');
});

// Grade names
check('Grade names', () => {
  eq(EDU.gpa5GradeName(4.5), 'A'); eq(EDU.gpa5GradeName(5), 'A+');
  eq(EDU.ugcGradeName(3.75), 'A'); eq(EDU.ugcGradeName(3.25), 'B+');
});

console.log(`\n${pass} engine checks passed`);
