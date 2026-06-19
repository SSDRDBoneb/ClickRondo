#import pygb as c
import pydirectinput as c
import keyboard as kb
import threading
import time


# Создание глобального ивента для остановки софтины
stop_event = threading.Event() 
# Счётчик текущих потоков. Может работать не корректно, но сойдёт
thread_cnt = 0 

# Конечно, функия прерывания сценациев
def stop(): 
    global thread_cnt
    if thread_cnt == 0:
        print("Trying attack to 0. Nothing to do")
    else:
        print("Stoping")
    stop_event.set()
    time.sleep(0.5)
    stop_event.clear()
    thread_cnt = 0

def clicker_main_point(x, y):
    i = 0
    while not stop_event.is_set() and i < 100:
        c.click(x=x, y=y, clicks=50, interval=0)
        i += 1
        print(i)

def clicker_main():
    while not stop_event.is_set():
        c.click(clicks=50, interval=0)

# Функция клика именно для указанной точки
def click_func_point(): 
    global thread_cnt
    x,y = map(int, input("Введите позицию через пробел (x y):\t").split())
   
    threading.Thread(target=clicker_main_point, args=(x, y), daemon=True).start()
    thread_cnt += 1
    print(f"[click_func_point] Starts {thread_cnt} process")

# Постоянный клик. Позволяет двигать курсор
def click_func(): 
    global thread_cnt
    threading.Thread(target=clicker_main, args=(), daemon=True).start()
    thread_cnt += 1
    print(f"[click_func] Starts {thread_cnt} process")


kb.add_hotkey("alt+a", click_func_point)
kb.add_hotkey("alt+d", click_func)
kb.add_hotkey("alt+s", stop)


x, y = c.position()
print(x, y)

# Нужно, чтобы прога не закрывалась сразу же. По сути, hotkey для закрытия
kb.wait("alt+x") 


