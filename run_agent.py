import asyncio
from agent.browser_controller import BrowserController
from agent.task_router import TaskRouter
from agent.llm_client import LLMClient
from dotenv import load_dotenv
import os


load_dotenv()


OPENAI_API_KEY = os.getenv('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')
if not OPENAI_API_KEY:
    print('Warning: OPENAI_API_KEY not set. LLM calls will fail until you export the key.')


async def main():
    print('Starting Autonomous Browser Agent prototype')
    browser = BrowserController(user_data_dir='./session')
    await browser.start() # opens visible browser


    llm = LLMClient(api_key=OPENAI_API_KEY)
    router = TaskRouter(browser=browser, llm=llm)


    try:
        while True:
            task = input('\nEnter task (or "exit"):\n> ').strip()
            if not task:
                continue
            if task.lower() in ('exit', 'quit'):
                break


            print('\n[agent] received task:', task)
            await router.handle_task(task)
    finally:
        await browser.close()


if __name__ == '__main__':
    asyncio.run(main())