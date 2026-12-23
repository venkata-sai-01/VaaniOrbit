const infer=require('./model.js'), assert=require('node:assert/strict');
const cases=[
 ['can we do some maths','calculator'],['show my folders','files'],
 ['launch notepad','editor'],['recite this','read'],['I need my explorer','files'],
 ['bring up',null],['open youtube',null],['delete files',null],['open files and editor',null],
 ['please do nothing',null],['hello',null],['please open',null],['do not open calculator',null]
];
for(const [s,a] of cases)assert.equal(infer(s),a,s);
console.log(cases.length+' offline inference cases passed');
