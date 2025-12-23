# examples/basic.py
"""
Простой демонстрационный скрипт.
Запуск: python examples/basic.py
Он откроет видимый браузер, подождёт (если нужно) пока ты вручную войдёшь в сайты,
затем отправит примерную задачу агенту и дождётся выполнения.
"""

import asyncio
import os
from dotenv import load_dotenv

# Подгружаем .env из корня проекта (если есть)
load_dotenv()

from agent.browser_controller import BrowserController
from agent.llm_client import LLMClient
from agent.task_router import TaskRouter

async def main():
    print("Demo start — Autonomous Browser Agent\n")
    # Проверим, есть ли ключ
    if not os.getenv("OPENAI_API_KEY"):
        print("Warning: OPENAI_API_KEY not found in environment. Экспортируй ключ в .env или окружение.")
        # продолжаем запускать браузер, но LLM-вызовы будут падать

    # 1) Запускаем браузер (persistent session)
    browser = BrowserController(user_data_dir="./session")
    await browser.start()
    print("Если нужно — в браузере можно вручную выполнить логин/авторизацию. Когда будете готовы, вернитесь в терминал.")

    # 2) Инициализируем LLM и маршрутизатор
    llm = LLMClient()  # берет ключ из окружения
    router = TaskRouter(browser=browser, llm=llm)

    # 3) Берём демонстрационный текстовый файл задачи (если есть)
    demo_path = os.path.join(os.path.dirname(__file__), "demo_task.txt")
    if os.path.exists(demo_path):
        with open(demo_path, "r", encoding="utf-8") as f:
            task_text = f.read().strip()
    else:
        # Если файла нет, используем встроенную простую задачу
        task_text = (
            "1) Open https://news.ycombinator.com\n"
            "2) Find the first 5 headlines and copy titles and links\n"
            "3) Return the list in the terminal\n"
        )

    print("\n--- DEMO TASK ---\n")
    print(task_text)
    print("\n--- STARTING AGENT ---\n")

    try:
        # Передаём задачу агенту (работает автономно по плану)
        await router.handle_task(task_text)
    except KeyboardInterrupt:
        print("\n[demo] Interrupted by user")
    except Exception as e:
        print("\n[demo] Error during execution:", e)
    finally:
        # Делаем скриншот/резервную запись — можно расширить
        pages = browser.pages()
        if pages:
            try:
                await pages[0].screenshot(path="logs/demo_end_snapshot.png")
                print("Saved snapshot: logs/demo_end_snapshot.png")
            except Exception:
                pass

        # Закрываем браузер и playwright
        await browser.close()
        print("\nDemo finished. Посмотри папку logs/ для снимков и результатов.")

if __name__ == "__main__":
    asyncio.run(main())
