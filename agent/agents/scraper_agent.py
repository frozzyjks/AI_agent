import asyncio
from playwright.async_api import TimeoutError as PWTimeout
from ..context_manager import visible_text_summary
from rich.console import Console
console = Console()


class ScraperAgent:
    def __init__(self, browser, llm):
        self.browser = browser
        self.llm = llm


    async def perform(self, instruction: str):
        console.log('[ScraperAgent] performing:', instruction)
        page = self.browser.pages()[0]
        els = await page.eval_on_selector_all('body *',
            '''(nodes) => nodes.filter(n=>n.offsetParent!==null && n.innerText && n.innerText.trim().length>0).slice(0,80).map(n=>({
            tag: n.tagName.toLowerCase(),
            text: n.innerText.slice(0,1500),
            xpath: (()=>{let p=[]; for(let el=n; el && el.nodeType===1; el=el.parentElement){ let idx=1; for(let s=el.previousSibling;s;s=s.previousSibling) if(s.nodeType===1 && s.tagName===el.tagName) idx++; p.unshift(el.tagName.toLowerCase()+'['+idx+']'); } return '/'+p.join('/')})(),
            attrs: Array.from(n.attributes||[]).reduce((acc,a)=>{acc[a.name]=a.value; return acc},{})
            }))''')
        summary = visible_text_summary(els, max_chars=3000)
        system = 'You are an assistant that extracts requested information from page summaries.'
        prompt = f"Page summary:\n{summary}\n\nInstruction: {instruction}\n\nGive a concise extraction or the steps to get the data. If multiple items, enumerate."
        resp = await self.llm.chat(system=system, user=prompt, max_tokens=512)
        print('\n[extract]\n', resp)
        await page.screenshot(path='logs/snapshot.png', full_page=False)