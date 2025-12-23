import asyncio
from rich.console import Console
console = Console()


class FormAgent:
    def __init__(self, browser, llm):
        self.browser = browser
        self.llm = llm


    async def perform(self, instruction: str):
        console.log('[FormAgent] performing:', instruction)
        page = self.browser.pages()[0]
        inputs = await page.eval_on_selector_all('input,textarea,select',
            '''nodes=>nodes.filter(n=>n.offsetParent!==null).map(n=>({
            tag:n.tagName.toLowerCase(),
            type:n.type||'',
            name:n.name||'',
            placeholder:n.placeholder||'',
            xpath:(()=>{let p=[]; for(let el=n; el && el.nodeType===1; el=el.parentElement){ let idx=1; for(let s=el.previousSibling;s;s=s.previousSibling) if(s.nodeType===1 && s.tagName===el.tagName) idx++; p.unshift(el.tagName.toLowerCase()+'['+idx+']'); } return '/'+p.join('/')})()
            }))''')
        system = 'You are a form-filling assistant. Given visible fields and an instruction, propose which fields to fill and sample values. Answer in JSON array: [{"xpath":"...","value":"..."}, ...]'
        user = f"Fields: {inputs}\nInstruction: {instruction}"
        resp = await self.llm.chat(system=system, user=user, max_tokens=400)
        print('\n[form plan]\n', resp)
        import json
        try:
            plan = json.loads(resp)
            for entry in plan:
                xpath = entry.get('xpath')
                value = entry.get('value')
                if not xpath or value is None:
                    continue
                await page.eval_on_selector_all('xpath='+xpath, 'nodes=>nodes.forEach(n=>n.value = "%s")' % str(value).replace('\"','\\\"'))
            await page.eval_on_selector('form', 'f=>f && f.submit && f.submit()')
            await asyncio.sleep(1)
        except Exception as e:
            print('[form_agent] could not parse form plan:', e)
            print('Please fill the form manually in browser and press Enter to continue...')
            input()