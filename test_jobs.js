const {reviewJob,prepareDraft}=require('./jobs.js'),assert=require('node:assert/strict');
const r=reviewJob('BCA 2027 Bengaluru. Python and SQL. 5–7 LPA','Python, SQL, Rust',4.5);
assert(r.candidate);
assert.deepEqual(r.matched,['Python','SQL']);
assert(!prepareDraft('Applicant','Developer',r.matched).includes('Rust'));
for(const s of ['BCA not eligible. 2027. 7 LPA','BCA 2026. Python 5 LPA','BCA 2027. 3-6 LPA','BCA 2027','2027. 5 LPA']){
 assert(!reviewJob(s,'',4.5).candidate,s);
}
console.log('Job review checks passed');

assert.deepEqual(reviewJob('JavaScript MySQL C++','Java, SQL, C++',4.5).matched,['C++']);
assert(!reviewJob('BCA 2027 Bengaluru Python up to 8 LPA','Python',4.5).candidate);
