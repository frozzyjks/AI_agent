import asyncio
from rich.console import Console
console = Console()


class ActionAgent:
    def __init__(self, browser, llm):
        self.browser = browser
        self.llm = llm


    async def perform(self, instruction: str):
        console.log('[ActionAgent] performing:', instruction)
        page = self.browser.pages()[0]
        candidates = await page.eval_on_selector_all('a,button,input[type=button],input[type=submit]',
            '''nodes=>nodes.filter(n=>n.offsetParent!==null).slice(0,60).map(n=>({
            tag:n.tagName.toLowerCase(),
            text:n.innerText||n.value||'',
            xpath:(()=>{let p=[]; for(let el=n; el && el.nodeType===1; el=el.parentElement){ let idx=1; for(let s=el.previousSibling;s;s=s.previousSibling) if(s.nodeType===1 && s.tagName===el.tagName) idx++; p.unshift(el.tagName.toLowerCase()+'['+idx+']'); } return '/'+p.join('/')})()
            }))''')
        system = 'You are a UI action selector. Choose the best candidate to click based on instruction. Reply with the xpath of the candidate.'
        user = f"Instruction: {instruction}\nCandidates: {candidates}"
        xpath = await self.llm.chat(system=system, user=user, max_tokens=200)
        xpath = xpath.strip()
        if xpath.startswith('/'):
            try:
                await page.eval_on_selector_all('xpath='+xpath, 'nodes=>nodes.forEach(n=>n.click())')
                await asyncio.sleep(1)
                console.log('Clicked', xpath)
            except Exception as e:
                print('[action_agent] click failed:', e)
        else:
            print('[action_agent] LLM did not return xpath. Response:', xpath)