import tomllib
import logging
import logging.config
import autopy as ap
import threading
import time
from pygb import moveTo

# Создание глобального ивента для остановки софтины


# Программные константы (подтягиваются из conf.toml)
class Backend():
    stop_event = threading.Event() 
    stop_event_move = threading.Event() 
    delay = 0
    sleep_time = 0.017
    x, y = 0, 0
    max_threads = 1
    start_threads = 0
    update_frequency = 30
    iterations = 100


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
        time.sleep(Backend.sleep_time + 0.01) # Чтобы успели потоки отрубиться. Херово работает из-за move
        Backend.logger.debug(f"Threads after stoping: {threading.active_count()}")


    @staticmethod
    def clicker_move():
        while not Backend.stop_event_move.is_set():
            try:
                moveTo(Backend.x, Backend.y)
            except Exception:
                Backend.logger.error("Move Error", exc_info=True)
                return

    @staticmethod
    def clicker_main():
        while not Backend.stop_event.is_set():
            ap.mouse.click(button=ap.mouse.Button.LEFT, delay=Backend.delay)
            time.sleep(Backend.sleep_time)
        Backend.stop_event_move.set()

    # Функция клика именно для указанной точки
    @staticmethod
    def click_func_point(): 
        Backend.logger.debug(f"Active threads: {threading.active_count()}")
        Backend.logger.debug(f"Start threads: {Backend.start_threads}")
        Backend.logger.debug(f"Max threads: {Backend.max_threads}")
        if threading.active_count() >= Backend.max_threads:
            Backend.logger.warning("Trying to start more threads than available")
            return
        
        Backend.stop_event.clear()
        Backend.stop_event_move.clear()
        threading.Thread(target=Backend.clicker_main, args=(), daemon=True).start()
        threading.Thread(target=Backend.clicker_move, args=(), daemon=True).start()
        Backend.logger.info(f"[click_func_point] Started {threading.active_count()} process")

    # Постоянный клик. Позволяет двигать курсор
    @staticmethod
    def click_func(): 
        if threading.active_count() >= Backend.max_threads:
            Backend.logger.warning("Trying to start more threads than available")
            return
        
        Backend.stop_event.clear()
        threading.Thread(target=Backend.clicker_main, args=(), daemon=True).start()
        Backend.logger.info(f"[click_func] Started {threading.active_count()} process")


    @staticmethod
    def set_point(x: int, y: int) -> None:
        Backend.x = x
        Backend.y = y
        Backend.logger.debug(f"get new x: {x} and y: {y}")
        Backend.logger.info(f"Using x: {Backend.x} and y: {Backend.y}")






