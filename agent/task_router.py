import asyncio
from .llm_client import LLMClient
from .browser_controller import BrowserController
from .agents.navigation_agent import NavigationAgent
from .agents.scraper_agent import ScraperAgent
from .agents.form_agent import FormAgent
from .agents.action_agent import ActionAgent
from .security import SecurityLayer


class TaskRouter:
    def __init__(self, browser: BrowserController, llm: LLMClient):
        self.browser = browser
        self.llm = llm
        self.nav = NavigationAgent(browser, llm)
        self.scraper = ScraperAgent(browser, llm)
        self.form = FormAgent(browser, llm)
        self.action = ActionAgent(browser, llm)
        self.security = SecurityLayer()


    async def handle_task(self, task_text: str):
        # 1. Ask LLM to produce a short plan (3-6 steps)
        system = 'You are an autonomous browser agent planner. Produce a short list of steps to accomplish the task. Use plain enumerated steps.'
        plan = await self.llm.chat(system=system, user=task_text, max_tokens=300)
        print('\n[planner]\n', plan)


        # naive parsing: split by lines with numbers
        steps = [s.strip() for s in plan.split('\n') if s.strip()]
        for idx, step in enumerate(steps, 1):
            print(f'\n[step {idx}] {step}')
            # simple dispatch: if step mentions "open" or "go to" -> navigation
            low = step.lower()
            try:
                if any(k in low for k in ('open', 'go to', 'visit', 'navigate')):
                    await self.nav.perform(step)
                elif any(k in low for k in ('extract', 'scrap', 'scrape', 'find', 'collect', 'copy')):
                    await self.scraper.perform(step)
                elif any(k in low for k in ('fill', 'submit', 'login', 'enter', 'type')):
                    # check security if sensitive
                    if 'pay' in low or 'delete' in low:
                        ok = self.security.request_confirmation(step)
                        if not ok:
                            print('[security] action cancelled by user')
                            return
                    await self.form.perform(step)
                elif any(k in low for k in ('click', 'press', 'open popup', 'close popup', 'select')):
                    # could be action
                    if 'pay' in low or 'delete' in low:
                        ok = self.security.request_confirmation(step)
                        if not ok:
                            print('[security] action cancelled by user')
                            return
                    await self.action.perform(step)
                else:
                    # fallback: try navigation then scraping
                    await self.nav.perform(step)
            except Exception as e:
                print('[router] error on step:', e)
                # try to adapt: ask LLM for recovery
                recover = await self.llm.chat(system='You are an assistant helping recover from a browser automation error.', user=f'step failed: {step}\nerror: {e}', max_tokens=300)
        print('\n[task] finished (or planner steps exhausted)')