import tomllib
import logging
import logging.config
import autopy as ap
import keyboard as kb
import threading
import time

# Загрузка конф. файлов для логгера
with open("log_conf.toml", "rb") as conf_file:
    config = tomllib.load(conf_file)
print(config)
logging.config.dictConfig(config)
logger = logging.getLogger("clickRondo")

# Создание глобального ивента для остановки софтины
stop_event = threading.Event() 


# Конечно, функия прерывания сценациев
def stop(): 
    if threading.active_count() == 1:
        logger.info("Zero sub-threads")
        return
    else:
        logger.info("Stop threads")
    logger.debug(f"Threads before stoping: {threading.active_count()}")
    stop_event.set()
    time.sleep(0.1)
    stop_event.clear()
    logger.debug(f"Threads after stoping: {threading.active_count()}")


def clicker_main_point(x, y):
    i = 0
    while not stop_event.is_set() and i < 100:
        ap.mouse.click(x, y, button=ap.mouse.Button.LEFT, delay=0)
        i += 1
        logger.debug(f"Click Iteration: {i}")

def clicker_main():
    while not stop_event.is_set():
        ap.mouse.click(button=ap.mouse.Button.LEFT, delay=0)
        time.sleep(0.0166)

# Функция клика именно для указанной точки
def click_func_point(): 
    # x,y = map(int, input("Введите позицию через пробел (x y):\t").split())
   
    threading.Thread(target=clicker_main_point, args=(x, y), daemon=True).start()
    logger.info(f"[click_func_point] Starts {threading.active_count()} process")

# Постоянный клик. Позволяет двигать курсор
def click_func(): 
    threading.Thread(target=clicker_main, args=(), daemon=True).start()
    logger.info(f"[click_func] Starts {threading.active_count()} process")


kb.add_hotkey("alt+a", click_func_point)
kb.add_hotkey("alt+d", click_func)
kb.add_hotkey("alt+s", stop)


x, y = ap.mouse.location()
print(x, y)

# Нужно, чтобы прога не закрывалась сразу же. По сути, hotkey для закрытия
kb.wait("alt+x") 


