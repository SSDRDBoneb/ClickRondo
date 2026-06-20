import tomllib
import logging
import logging.config
import autopy as ap
import keyboard as kb
import threading
import time

# Создание глобального ивента для остановки софтины
stop_event = threading.Event() 

# Программные константы (подтягиваются из conf.toml)
delay = 0
sleep_time = 0.0162
x, y = 0, 0
max_threads = 1

def set_const():
    # Можно уровень логов задавать тут, но перезаписывать словарь конфига логов перед загрузкой в объект класса. Интерпретацию можно сделать через switch-case/dict или напрямую
    global delay, sleep_time, max_threads
    with open("conf.toml", "rb") as conf_file:
        conf = tomllib.load(conf_file)
    logger.debug("Conf file load is success")
    logger.debug(f"Conf file: {conf}")
    delay = conf["mouse"]["delay"]
    sleep_time = conf["mouse"]["sleep"]
    #x, y = conf["mouse"]["x"], conf["mouse"]["y"]
    max_threads = conf["common"]["max_threads"] + start_threads

# Конечно, функия прерывания сценациев
def stop(): 
    if threading.active_count() == start_threads:
        logger.info("Zero sub-threads")
        return
    else:
        logger.info("Stop threads")
    logger.debug(f"Threads before stoping: {threading.active_count()}")
    stop_event.set()
    time.sleep(sleep_time + 0.01) # Чтобы успели потоки отрубиться
    stop_event.clear()
    logger.debug(f"Threads after stoping: {threading.active_count()}")


def clicker_main_point(x, y):
    i = 0
    while not stop_event.is_set() and i < 100:
        ap.mouse.move(x, y)
        ap.mouse.click(button=ap.mouse.Button.LEFT, delay=0)
        time.sleep(sleep_time)
        i += 1
        logger.debug(f"Click Iteration: {i}")

def clicker_main():
    while not stop_event.is_set():
        ap.mouse.click(button=ap.mouse.Button.LEFT, delay=0)
        time.sleep(sleep_time)

# Функция клика именно для указанной точки
def click_func_point(x=0, y=0): 
    if threading.active_count() >= max_threads:
        logger.warning("Trying to start more threads than available")
        return
    
    threading.Thread(target=clicker_main_point, args=(x, y), daemon=True).start()
    logger.info(f"[click_func_point] Starts {threading.active_count()} process")

# Постоянный клик. Позволяет двигать курсор
def click_func(): 
    if threading.active_count() >= max_threads:
        logger.warning("Trying to start more threads than available")
        return
    
    threading.Thread(target=clicker_main, args=(), daemon=True).start()
    logger.info(f"[click_func] Starts {threading.active_count()} process")


# Загрузка конф. файлов для логгера
with open("log_conf.toml", "rb") as conf_file:
    log_config = tomllib.load(conf_file)

logging.config.dictConfig(log_config)
logger = logging.getLogger("clickRondo")
logger.debug(f"log_config: {log_config}")


kb.add_hotkey("alt+a", click_func_point)
kb.add_hotkey("alt+d", click_func)
kb.add_hotkey("alt+s", stop)

start_threads = threading.active_count()

set_const()



# Нужно, чтобы прога не закрывалась сразу же. По сути, hotkey для закрытия
kb.wait("alt+x") 


