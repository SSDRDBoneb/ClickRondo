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
    stop_event = threading.Event() # остановка всех потоков
    stop_event_move = threading.Event() # остановка подпотока в связке перемещение-клик
    delay = 0
    sleep_time = 0.017
    x, y = 1, 1
    max_threads = 1
    start_threads = 0
    update_frequency = 30
    iterations = 100
    iteration_lim = 0

    # Загрузка конф. файлов для логгера
    with open("log_conf.toml", "rb") as conf_file:
        log_config = tomllib.load(conf_file)

    logging.config.dictConfig(log_config)
    logger = logging.getLogger("clickRondo")
    #logger.debug(f"log_config: {log_config}")

    @staticmethod
    def set_const():
        # Можно уровень логов задавать тут, но перезаписывать словарь конфига логов перед загрузкой в объект класса. Интерпретацию можно сделать через switch-case/dict или напрямую
        #global delay, sleep_time, max_threads
        with open("conf.toml", "rb") as conf_file:
            conf = tomllib.load(conf_file)
        Backend.logger.debug("Conf file load is success")
        #Backend.logger.debug(f"Conf file: {conf}")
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
        """Только перемещение"""
        while not Backend.stop_event_move.is_set():
            try:
                moveTo(Backend.x, Backend.y)
            except Exception:
                Backend.logger.error("Move Error", exc_info=True)
                return

    @staticmethod
    def clicker_main(point: bool=False) -> None:
        """Просто клик и контроль функции 'clicker_move()' """

        if point:
            Backend.stop_event_move.clear()
            threading.Thread(target=Backend.clicker_move, args=(), daemon=True).start()

        iteration_lim = Backend.iteration_lim
        i = 0
        while not Backend.stop_event.is_set() and (iteration_lim > i or iteration_lim == 0):
            ap.mouse.click(button=ap.mouse.Button.LEFT, delay=Backend.delay)
            time.sleep(Backend.sleep_time)
           
            if (iteration_lim != 0):
                i += 1
                Backend.logger.debug(f"Iteration № {i}")
                
        Backend.stop_event_move.set()

    # Постоянный клик. Позволяет двигать курсор
    @staticmethod
    def click_func(point: bool = False): 
        if threading.active_count() >= Backend.max_threads:
            Backend.logger.warning("Trying to start more threads than available")
            return
        
        Backend.stop_event.clear()
        threading.Thread(target=Backend.clicker_main, args=(point, ), daemon=True).start()
        Backend.logger.info(f"[click_func] Started {threading.active_count()} process")


    @staticmethod
    def set_point(x: int, y: int) -> None:
        Backend.x = x
        Backend.y = y
        Backend.logger.debug(f"get new x: {x} and y: {y}")
        Backend.logger.info(f"Using x: {Backend.x} and y: {Backend.y}")

    @staticmethod
    def set_iteration_limit(lim: int) -> None:
        Backend.iteration_lim = lim
        Backend.logger.debug(f"get new lim: {lim}")
        Backend.logger.info(f"Using x: {Backend.iteration_lim}")







