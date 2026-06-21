import tomllib
import logging
import logging.config
import autopy as ap
import threading
import time

# Создание глобального ивента для остановки софтины


# Программные константы (подтягиваются из conf.toml)
class Backend():
    stop_event = threading.Event() 
    delay = 0
    sleep_time = 0.0162
    x, y = 0, 0
    max_threads = 1
    start_threads = 0

    # Загрузка конф. файлов для логгера
    with open("log_conf.toml", "rb") as conf_file:
        log_config = tomllib.load(conf_file)

    logging.config.dictConfig(log_config)
    logger = logging.getLogger("clickRondo")
    logger.debug(f"log_config: {log_config}")

    @staticmethod
    def set_const():
        # Можно уровень логов задавать тут, но перезаписывать словарь конфига логов перед загрузкой в объект класса. Интерпретацию можно сделать через switch-case/dict или напрямую
        #global delay, sleep_time, max_threads
        with open("conf.toml", "rb") as conf_file:
            conf = tomllib.load(conf_file)
        Backend.logger.debug("Conf file load is success")
        Backend.logger.debug(f"Conf file: {conf}")
        Backend.delay = conf["mouse"]["delay"]
        Backend.sleep_time = conf["mouse"]["sleep"]
        #x, y = conf["mouse"]["x"], conf["mouse"]["y"]
        Backend.start_threads = threading.active_count()
        Backend.max_threads = conf["common"]["max_threads"] + Backend.start_threads

    # Конечно, функия прерывания сценациев
    @staticmethod
    def stop(): 
        Backend.logger.debug(f"Active threads: {threading.active_count()}")
        Backend.logger.debug(f"Start threads: {Backend.start_threads}")
        Backend.logger.debug(f"Max threads: {Backend.max_threads}")
        if threading.active_count() == Backend.start_threads:
            Backend.logger.info("Zero sub-threads")
            return
        else:
            Backend.logger.info("Stop threads")
        Backend.logger.debug(f"Threads before stoping: {threading.active_count()}")
        Backend.stop_event.set()
        time.sleep(Backend.sleep_time + 0.01) # Чтобы успели потоки отрубиться
        Backend.stop_event.clear()
        Backend.logger.debug(f"Threads after stoping: {threading.active_count()}")


    @staticmethod
    def clicker_main_point(x, y):
        i = 0
        while not Backend.stop_event.is_set() and i < 100:
            ap.mouse.move(x, y)
            ap.mouse.click(button=ap.mouse.Button.LEFT, delay=0)
            time.sleep(Backend.sleep_time)
            i += 1
            Backend.logger.debug(f"Click Iteration: {i}")

    @staticmethod
    def clicker_main():
        while not Backend.stop_event.is_set():
            ap.mouse.click(button=ap.mouse.Button.LEFT, delay=0)
            time.sleep(Backend.sleep_time)

    # Функция клика именно для указанной точки
    @staticmethod
    def click_func_point(x=0, y=0): 
        Backend.logger.debug(f"Active threads: {threading.active_count()}")
        Backend.logger.debug(f"Start threads: {Backend.start_threads}")
        Backend.logger.debug(f"Max threads: {Backend.max_threads}")
        if threading.active_count() >= Backend.max_threads:
            Backend.logger.warning("Trying to start more threads than available")
            return
        
        threading.Thread(target=Backend.clicker_main_point, args=(x, y), daemon=True).start()
        Backend.logger.info(f"[click_func_point] Starts {threading.active_count()} process")

    # Постоянный клик. Позволяет двигать курсор
    @staticmethod
    def click_func(): 
        if threading.active_count() >= Backend.max_threads:
            Backend.logger.warning("Trying to start more threads than available")
            return
        
        threading.Thread(target=Backend.clicker_main, args=(), daemon=True).start()
        Backend.logger.info(f"[click_func] Starts {threading.active_count()} process")









