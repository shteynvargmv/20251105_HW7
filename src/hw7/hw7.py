"""Python. Модуль asyncio."""
import asyncio
import threading as th
import time
import tkinter as tk
from pathlib import Path
from tkinter import scrolledtext

import aiofiles
import aiohttp
import requests

# Сайт https://loremflickr.com/1280/720/kittens не работает без VPN, 
# поэтому использую простой генератор картинок, но если есть VPN, 
# то должно работать и с https://loremflickr.com/1280/720/kittens,
# (нужно заменить сайт в строке ниже)
url = 'https://dummyimage.com/600x400/caeded/7273e6.jpg&text=Kitten' #'https://loremflickr.com/1280/720/kittens'

root = tk.Tk()
root.title('Демонстрация синхронной/асинхронной работы')
root.geometry('650x500')
root.config(bg='#498ca7')

def async_form():
    """Асинхронное выполнение: главная подпрограмма."""
    global start_time
    start_time = time.time()
    update_label('\n\nАсинхронное выполнение:')
    #запуск потока
    thread = th.Thread(target=run_async)
    thread.start()

async def get_cats_async():
    """Асинхронное выполнение: сбор задач asyncio."""
    global start_time
    tasks = []
    async with asyncio.TaskGroup() as atg:    
        for i in range(5):
            task = atg.create_task(get_cat_async_to(i)) 
            tasks.append(task)
    await asyncio.gather(*tasks)
    end_time = time.time()
    execution_time = end_time - start_time
    update_label(f'\nОбщее время выполнения: {execution_time:.6f} секунд')

def run_async():
    """Асинхронное выполнение: запуск asyncio."""
    asyncio.run(get_cats_async())  

async def get_cat_async_to(num):
    """Асинхронное выполнение: скачать и сохранить котика. Добавила timeout."""
    try:
        # Оборачиваем весь процесс в wait_for
        await asyncio.wait_for(
            get_cat_async(num), 
            timeout=5
        )
    except asyncio.TimeoutError:
        save_path = Path(rf'C:\TMP\kitten_async_{num+1}.jpg')
        update_label(f'\nTimed out {save_path}')
        # Очистка частично записанного файла        
        save_path.unlink(missing_ok=True)

async def get_cat_async(num):
    """Асинхронное выполнение: скачать и сохранить котика."""
    start_time = time.time()

    save_path = Path(rf'C:\TMP\kitten_async_{num+1}.jpg')
    save_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        async with aiohttp.ClientSession() as session:  # noqa: SIM117
            async with session.get(f'{url}_{num+1}') as response:
                response.raise_for_status() 
                async with aiofiles.open(save_path, 'wb') as file:
                    await asyncio.wait_for(file.write(await response.read()), timeout=5)

        end_time = time.time()
        execution_time = end_time - start_time
        update_label(f'\nФайл  {save_path} сохранен, время выполнения: {execution_time:.6f} секунд')
        
    except aiohttp.ClientResponseError as e:
        update_label(f'\nОшибка при скачивании {save_path}: \n{e}')

    except IOError as e:
        update_label(f'\nОшибка при сохранении файла {save_path}: \n{e}')

def update_label(new_text):
    """Добавляет на экран строку new_text."""
    text_label.insert(tk.END, new_text)


def sync_form():
    """Cинхронное выполнение: главная подпрограмма."""
    start_time = time.time()
    update_label('\n\nСинхронное выполнение:')
    for i in range(5):
        get_cat_sync(i)
    end_time = time.time() 
    execution_time = end_time - start_time
    update_label(f'\nОбщее время выполнения: {execution_time:.6f} секунд')

frame = tk.Frame(root)
frame.pack(pady=20)

button_sync = tk.Button(
    frame,
    text='Синхронное выполнение',
    font=('Arial',12),
    command = sync_form,
    width = 25,     
    padx=20
    ).pack(side='left')

button_async = tk.Button(
    frame,
    text='Асинхронное выполнение',
    font=('Arial',12),
    command = async_form,
    width = 25,
    padx=20
    ).pack(side='left')

text_label = scrolledtext.ScrolledText(root, width=650, height=400, background='#cae3ed')
text_label.pack(padx=10, pady=10)

def get_cat_sync(num):
    """Cинхронное выполнение: скачать и сохранить котика."""
    start_time = time.time()

    save_path = Path(rf'C:\TMP\kitten_sync_{num+1}.jpg')
    save_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        response = requests.get(f'{url}_{num+1}', timeout=5)
        response.raise_for_status() 
        
        with Path.open(save_path, 'wb') as file:
            file.write(response.content)
            
        end_time = time.time()
        execution_time = end_time - start_time
        update_label(f'\nФайл  {save_path} сохранен, время выполнения: {execution_time:.6f} секунд')
        
    except requests.exceptions.RequestException as e:
        update_label(f'\nОшибка при скачивании {save_path}: \n{e}')

    except IOError as e:
        update_label(f'\nОшибка при сохранении файла {save_path}: \n{e}')


if __name__ == '__main__':
    root.mainloop()