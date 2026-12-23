'use strict';
function reviewJob(text,skills,min){
  const input=text.replace(/\s+/g,' ').trim();
  if(!input)throw Error('Paste a job description first.');
  const bca=/\bb\.?c\.?a\b|bachelor of computer applications/i;
  const bad=/\b(?:no|except|excluding|without)\s+b\.?c\.?a\b|b\.?c\.?a\b.{0,30}(?:not eligible|ineligible|excluded|not accepted)/i;
  const batch=/\b2027\b/;
  const pay=input.match(/(?:₹|rs\.?|inr)?\s*(\d{1,2}(?:\.\d+)?)\s*(?:(?:-|–|to)\s*(\d{1,2}(?:\.\d+)?)\s*)?(?:lpa|lakhs? (?:per annum|p.a.))/i);
  const lower=pay?Number(pay[1]):null;
  const threshold=Number(min);
  if(!Number.isFinite(threshold)||threshold<0)throw Error('Check the salary threshold.');
  const matched=[...new Set(skills.split(/[,\n]/).map(x=>x.trim()).filter(x=>x&&new RegExp('(?:^|[^a-z0-9_+#])'+x.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+'(?![a-z0-9_+#])','i').test(input)))];
  const flags=[bad.test(input)?'BCA exclusion detected':bca.test(input)?'BCA mentioned':'BCA unclear',
    batch.test(input)?'2027 mentioned':'Graduation year unclear',
    pay?('Listed pay starts at '+lower+' LPA'+(lower<threshold?' • below target':'')):'Pay unclear',
    /bengaluru|bangalore/i.test(input)?'Bengaluru mentioned':'Location needs review',
    'Matched skills • '+(matched.join(', ')||'none supplied or found')];
  const candidate=!bad.test(input)&&bca.test(input)&&batch.test(input)&&lower!==null&&lower>=threshold&&/bengaluru|bangalore/i.test(input)&&matched.length>0&&!/up to|upto|maximum|2027.{0,20}(?:excluded|not eligible|ineligible)/i.test(input);
  return {flags,candidate,matched,summary:(candidate?'Potential match — verify the full listing':'Review required')+'\n'+flags.join('\n')};
}
function prepareDraft(name,role,skills){
  const candidate=name.trim()||'[Your name]';
  return 'Dear Hiring Team,\n\nI would like to apply for '+(role.trim()||'[role]')+'. '+(skills.length?'My relevant skills include '+skills.join(', ')+'. ':'')+'I would welcome the opportunity to discuss how I could contribute to your team.\n\nThank you,\n'+candidate;
}
function fillReviewed(values){
  // This function runs in the active tab. It has no access to popup state.
  const fields={name:['name','full name','fullname','applicant name'],email:['email','email address','e mail'],phone:['phone','telephone','mobile','mobile number','phone number','tel']};
  const normal=s=>(s||'').toLowerCase().replace(/[_*:-]/g,' ').replace(/\s+/g,' ').trim();
  const inputs=[...document.querySelectorAll('input')].filter(el=>['text','email','tel'].includes(el.type)&&!el.disabled&&!el.readOnly&&!el.value&&el.getClientRects().length&&getComputedStyle(el).visibility==='visible');
  const done=[];
  for(const [key,aliases] of Object.entries(fields)){
    if(!values[key])continue;
    const choices=inputs.filter(el=>{
      const caption=el.labels?.[0]?.textContent||el.getAttribute('aria-label')||el.placeholder||el.name;
      return !el.value&&aliases.includes(normal(caption));
    });
    if(choices.length!==1)continue;
    const el=choices[0];
    if(el.maxLength>0&&values[key].length>el.maxLength)continue;
    Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(el,values[key]);
    el.dispatchEvent(new Event('input',{bubbles:true}));
    el.dispatchEvent(new Event('change',{bubbles:true}));
    if(el.value===values[key])done.push(key);
  }
  return done;
}
if(typeof module!=='undefined')module.exports={reviewJob,prepareDraft};
