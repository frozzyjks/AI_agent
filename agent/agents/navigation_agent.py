import asyncio
from rich.console import Console
console = Console()


class NavigationAgent:
    def __init__(self, browser, llm):
        self.browser = browser
        self.llm = llm


    async def perform(self, instruction: str):
        console.log('[NavigationAgent] performing:', instruction)
        import re
        m = re.search(r'https?://[^\s,;]+', instruction)
        pages = self.browser.pages()
        page = pages[0]
        if m:
            url = m.group(0)
            await page.goto(url)
            console.log('Navigated to', url)
            await asyncio.sleep(1)
            return
        system = 'You are a web navigation assistant. If user instruction is to find a website, respond with either a single URL or a search query.'
        resp = await self.llm.chat(system=system, user=instruction, max_tokens=150)
        resp = resp.strip()
        if resp.startswith('http'):
            await page.goto(resp)
            console.log('Navigated to', resp)
            await asyncio.sleep(1)
            return
        # treat resp as search query
        search_url = f"https://www.google.com/search?q={resp.replace(' ', '+')}"
        await page.goto(search_url)
        console.log('Searched for', resp)
        await asyncio.sleep(1)