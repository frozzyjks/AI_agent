import asyncio
from playwright.async_api import async_playwright
from rich.console import Console


console = Console()


class BrowserController:
    def __init__(self, user_data_dir: str = './session'):
        self.user_data_dir = user_data_dir
        self.play = None
        self.context = None
        self.browser = None


    async def start(self):
        self.play = await async_playwright().start()
        # persistent context keeps login/session data
        self.context = await self.play.chromium.launch_persistent_context(
            user_data_dir=self.user_data_dir,
            headless=False,
            args=["--start-maximized"],
        )
        # create a page if none
        if len(self.context.pages) == 0:
            await self.context.new_page()
        console.log('Browser started with persistent session in', self.user_data_dir)


    def pages(self):
        return self.context.pages


    async def new_page(self):
        return await self.context.new_page()


    async def close(self):
        if self.context:
            await self.context.close()
        if self.play:
            await self.play.stop()
        console.log('Browser closed')