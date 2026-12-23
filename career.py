"""Job workflow for a fresh, visible Playwright session. Never submits."""
import re
from io import BytesIO
from pathlib import Path
from urllib.parse import urlparse,quote_plus
from typing import TypedDict

ROOT=Path(__file__).resolve().parent
SKILLS=('Python','Java','JavaScript','TypeScript','React','FastAPI','Django','Flask','SQL','MySQL','PostgreSQL','Git','GitHub','HTML','CSS','C++','Linux','AWS','Excel','Power BI','Kotlin','Rust','C#')
POSITIVES=r'\b(?:your application has been (?:received|submitted)|we (?:have )?received your application|application submitted successfully|thank you for applying)\b'
NEGATIVES=r'\b(?:not submitted|submission failed|failed to submit|could not submit|unsuccessful|unable to submit|not received|not been submitted)\b'


def contact_status(text):
    if re.search(NEGATIVES,text,re.I):
        return 'Possible failure. Inspect the form before retrying.'
    found=re.search(POSITIVES,text,re.I)
    if found:
        return 'Confirmation text detected • '+found.group(0)+'. Verify the employer and application ID.'
    return 'Unconfirmed. Look for a receipt from the employer.'


def resume_text(path):
    p=Path(path).expanduser()
    if p.stat().st_size>5000000:
        raise ValueError('Use a file under 5 MB')
    return extract_document(BytesIO(p.read_bytes()),p.suffix.lower()[1:])


def extract_document(p,kind):
    if kind=='pdf':
        from pypdf import PdfReader
        pdf=PdfReader(p)
        return '\n'.join((page.extract_text() or '') for page in pdf.pages[:10])[:50000]
    if kind=='docx':
        from zipfile import ZipFile
        with ZipFile(p) as z:
            if sum(i.file_size for i in z.infolist())>30000000:raise ValueError()
        p.seek(0)
        from docx import Document
        return '\n'.join(x.text for x in Document(p).paragraphs)[:50000]
    if kind=='txt':
        return p.read().decode('utf-8')[:50000]
    raise ValueError('Use TXT, DOCX or a text-based PDF')


def skills_in(text):
    return [s for s in SKILLS if re.search(r'(?<![\w+#])'+re.escape(s)+r'(?![\w+#])',text,re.I)]


class Vacancy(TypedDict,total=False):
    listing:str
    resume:str
    minimum:float
    location:str
    skills:list
    reasons:list
    matched:list
    candidate:bool


def extract(state):
    return {'skills':skills_in(state['resume'])}


def evaluate(state):
    text=' '.join(state['listing'].split())
    reasons=[]
    for pattern,label in [(r'\bb\.?c\.?a\b|bachelor of computer applications','BCA'),(r'\b2027\b','2027')]:
        if not re.search(pattern,text,re.I):reasons.append('Missing '+label)
    city=state.get('location','Bengaluru').strip().lower()
    if city and city not in text.lower() and not (city=='bengaluru' and 'bangalore' in text.lower()):
        reasons.append('Location unclear')
    if re.search(r'(?:no|excluding|except)\s+bca\b|\bbca\b.{0,32}(?:not eligible|excluded|ineligible|not accepted)|2027.{0,18}(?:excluded|ineligible|not eligible)',text,re.I):
        reasons.append('Exclusion found')
    salary=re.findall(r'\b(\d{1,2}(?:\.\d+)?)\s*(?:(?:-|–|to)\s*\d+(?:\.\d+)?)?\s*(?:lpa|lakhs? per annum)\b',text,re.I)
    if len(salary)!=1 or re.search(r'up to|upto|maximum',text,re.I):
        reasons.append('Verify pay')
    elif float(salary[0])<float(state.get('minimum',4.5)):
        reasons.append('Below pay threshold')
    matched=[s for s in state['skills'] if s in skills_in(text)]
    if not matched:reasons.append('No matching résumé terms')
    return {'candidate':not reasons,'matched':matched,'reasons':reasons}


def workflow():
    from langgraph.graph import StateGraph,START,END
    g=StateGraph(Vacancy)
    g.add_node('read_resume',extract)
    g.add_node('check_listing',evaluate)
    g.add_edge(START,'read_resume')
    g.add_edge('read_resume','check_listing')
    g.add_edge('check_listing',END)
    return g.compile()


def inspect_form(page,values):
    helper=(ROOT/'jobs.js').read_text(encoding='utf-8').split('function fillReviewed(values){',1)[1].split("if(typeof module",1)[0]
    return page.evaluate('(values)=>{'+helper,values)


def visible_links(page):
    return page.evaluate("""() => [...document.links].filter(a=>a.getClientRects().length &&
     /^https:/.test(a.href)&&/^(apply|apply now|apply for (this )?(job|role|position))$/i.test(a.innerText.trim()))
     .map(a=>a.href).slice(0,8)""")


def offer_resume(form,target,resume,confirm=input):
    path=Path(resume).resolve()
    if form.url!=target or not target.startswith('https://'):return False
    control=form.locator('input[type=file]:visible:enabled')
    if control.count()!=1:return False
    label=control.evaluate("""el => [el.name,el.id,el.getAttribute('aria-label'),el.labels?.[0]?.innerText].join(' ')""")
    if not re.search(r'resume|résumé|curriculum|\bcv\b',label,re.I):return False
    if confirm(f'Upload {path.name} to {urlparse(target).hostname}? This may share it immediately. Type UPLOAD: ')!='UPLOAD':
        return False
    if form.url!=target or control.count()!=1:return False
    control.set_input_files(str(path),timeout=5000)
    return True


def launch(query,resume,minimum,location):
    from playwright.sync_api import sync_playwright,Error
    graph=workflow()
    cv=resume_text(resume)
    if not cv.strip():raise ValueError('Could not read résumé. Use a text PDF or TXT.')
    with sync_playwright() as pw:
        try:browser=pw.chromium.launch(channel='chrome',headless=False)
        except Error:browser=pw.chromium.launch(headless=False)
        ctx=browser.new_context()
        page=ctx.new_page()
        page.goto('https://www.google.com/search?q='+quote_plus(query),wait_until='domcontentloaded')
        print('Select a listing in this fresh browser. Use Ctrl+C to stop.')
        try:
            while True:
                if input('Enter to review open tabs or q to finish: ').strip()=='q':break
                pages=[p for p in ctx.pages if p.url.startswith('https://')]
                for i,p in enumerate(pages):print(i,urlparse(p.url).hostname,p.title()[:80])
                choice=input('Listing tab number: ')
                if not choice.isdigit() or int(choice)>=len(pages):continue
                listing=pages[int(choice)]
                result=graph.invoke(dict(listing=listing.locator('body').inner_text(timeout=5000)[:50000],resume=cv,minimum=minimum,location=location))
                print('Résumé keywords:',', '.join(result['matched']) or 'none')
                if not result['candidate']:
                    print('Review required:',', '.join(result['reasons']))
                    continue
                print('Potential match. Verify eligibility and employer before continuing.')
                links=visible_links(listing)
                for i,url in enumerate(links):print(i,url[:180])
                choice=input('Application link number, here for this page, or Enter to skip: ').strip()
                if choice=='here':form=listing
                elif choice.isdigit() and int(choice)<len(links):
                    form=ctx.new_page()
                    form.goto(links[int(choice)],wait_until='domcontentloaded')
                else:continue
                form.bring_to_front()
                target=form.url
                if not target.startswith('https://'):continue
                print('Destination:',target[:200])
                values={key:input('Verified '+key+' or blank to skip: ').strip() for key in ['name','email','phone']}
                print('Site may save immediately.',values)
                if input('Type FILL to share these values: ')!='FILL' or form.url!=target:continue
                print('Fields changed:',inspect_form(form,values))
                if offer_resume(form,target,resume):print('File selected. Verify the upload on the form.')
                print('Review all fields. You choose whether to submit in the browser.')
                if input('After your decision, type CHECK to read this page: ')=='CHECK':
                    host=urlparse(form.url).hostname
                    outcome=contact_status(form.locator('body').inner_text(timeout=5000))
                    print(host,outcome)
                    if input('Type SAVE to log only the host, time and status in your local profile: ')=='SAVE':
                        import sqlite3
                        folder=Path.home()/'.vaaniorbit'
                        folder.mkdir(mode=0o700,exist_ok=True)
                        db=sqlite3.connect(folder/'receipts.sqlite3')
                        try:
                            with db:
                                db.execute('CREATE TABLE IF NOT EXISTS receipts (at TEXT,host TEXT,status TEXT)')
                                db.execute("INSERT INTO receipts VALUES(datetime('now'),?,?)",(host,outcome))
                        finally:db.close()
                        print('Saved locally')
        finally:browser.close()


if __name__=='__main__':
    import argparse
    arg=argparse.ArgumentParser()
    arg.add_argument('resume')
    arg.add_argument('--minimum',type=float,default=4.5)
    arg.add_argument('--location',default='Bengaluru')
    arg.add_argument('--query',default='BCA 2027 fresher jobs in Bengaluru')
    args=arg.parse_args()
    launch(args.query,args.resume,args.minimum,args.location)
