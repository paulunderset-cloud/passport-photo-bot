import logging
import traceback
import multiprocessing

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


def run_global():
    try:
        from bots.bot_global import main
        main()
    except Exception as e:
        print("\n🔥 GLOBAL BOT ERROR")
        print(e)
        traceback.print_exc()


def run_ru():
    try:
        from bots.bot_ru import main
        main()
    except Exception as e:
        print("\n🔥 RU BOT ERROR")
        print(e)
        traceback.print_exc()


if __name__ == "__main__":
    logger.info("Starting both bots...")

    p1 = multiprocessing.Process(target=run_global)
    p2 = multiprocessing.Process(target=run_ru)

    p1.start()
    p2.start()

    p1.join()
    p2.join()