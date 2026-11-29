import os
import telebot
from telebot import TeleBot, types
from bs4 import BeautifulSoup
from curl_cffi import requests
from PIL import Image
import time
import random
import sqlite3
import traceback
import bs4
from zipfile import ZipFile
from datetime import datetime, timedelta
import json

FILE_NAME = 'stat.json'

def load_data():
    with open(FILE_NAME, 'r', encoding='utf-8') as f:
        return json.load(f)

data = load_data()

def save_data(data):
    with open(FILE_NAME, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4)

def toggle_value(index):
    data = load_data()
    values = data['values']
    if index < 0 or index >= len(values):
        raise IndexError('Неверный индекс')
    # переключение 0 <-> 1
    values[index] = 1 if values[index] == 0 else 0
    save_data(data)
    return values

def now_str():
    return datetime.now().strftime('%H:%M:%S') + " - "

print(now_str(), '---///Запуск бота///---')

token = os.getenv("BOT_TOKEN2")
bot = telebot.TeleBot(token)

proxy_url = os.getenv("PROXY_URL")
proxies = {"http": proxy_url, "https": proxy_url} if proxy_url else None

con = sqlite3.connect('modtitle.db')
cur = con.cursor()

icon = '🌾'
icon_ivent = '☑️'
icon2 = '🌱'
icon2_ivent = '🍀'

headers = {
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
    'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7',
    'Upgrade-Insecure-Requests': '1'
}

def fetch_url(url, timeout=15):
    return requests.get(
        url,
        headers=headers,
        impersonate="chrome",
        proxies=proxies,
        timeout=timeout
    )

def get_soup(url):
    try:
        page = fetch_url(url, timeout=15)
        if page.status_code != 200:
            print(now_str(), f"⚠️ Ошибка HTTP {page.status_code} при запросе к {url}")
            return None
        return BeautifulSoup(page.content, "html.parser")
    except Exception as e:
        print(now_str(), f"⚠️ Сетевая ошибка при запросе к {url}: {e}")
        return None

def check():
    global data
    data = load_data()
    
    cur.execute("SELECT title_1,title_2,title_3,title_4,title_5,title_6,title_7 FROM TITLE") 
    title_db = cur.fetchone()
    if not title_db:
        print(now_str(), '❌ Таблица TITLE пуста!')
        return
    print(now_str(), 'БД подключена')
    
    all_title = []
    url_title_pc = [
        'https://ru-minecraft.ru/mody-minecraft/',
        'https://ru-minecraft.ru/mody-minecraft/shaders/',
        'https://ru-minecraft.ru/karty-dlja-minecraft/'
    ]
    
    url_title_pe = [
        'https://mcpehub.org/mods/',
        'https://mcpehub.org/shaders/',
        'https://mcpehub.org/textures/',
        'https://mcpehub.org/maps/'
    ]

    print(now_str(), 'Загрузка названий ПК...')
    for URL in url_title_pc:
        soup = get_soup(URL)
        random_time()
        if not soup:
            return
        
        h2_tag = soup.find("h2", class_="news__title")
        if h2_tag and h2_tag.find('a'):
            title = h2_tag.find('a').getText(strip=True)
            all_title.append(title)
            print(now_str(), URL)
        else:
            print(now_str(), f"❌ Не найден тег news__title на {URL}. Возможно, сработала капча или изменилась верстка.")
            print(soup.prettify()[:600])
            return
        
    print(now_str(), 'Загрузка названий ПЕ...')    
    for URL in url_title_pe:
        soup = get_soup(URL)
        random_time()
        if not soup:
            return
            
        h2_tag = soup.find("h2", class_="black medium")
        if h2_tag:
            title = h2_tag.getText(strip=True)
            all_title.append(title)
            print(now_str(), URL)
        else:
            print(now_str(), f"❌ Не найден тег black medium на {URL}. Возможно, сработала капча или изменилась верстка.")
            print(soup.prettify()[:600])
            return
       
    if title_db[0].strip() != all_title[0]:
        pc('https://ru-minecraft.ru/mody-minecraft/')
        print(now_str(), '✅ https://ru-minecraft.ru/mody-minecraft/')
    if title_db[1].strip() != all_title[1]:
        pc('https://ru-minecraft.ru/mody-minecraft/shaders/')
        print(now_str(), '✅ https://ru-minecraft.ru/mody-minecraft/shaders/')
    if title_db[2].strip() != all_title[2]:
        pc('https://ru-minecraft.ru/karty-dlja-minecraft/')
        print(now_str(), '✅ https://ru-minecraft.ru/karty-dlja-minecraft/')
    if title_db[3].strip() != all_title[3]:
        pe('https://mcpehub.org/mods/')
        print(now_str(), '✅ https://mcpehub.org/mods/')
    if title_db[4].strip() != all_title[4]:
        pe('https://mcpehub.org/shaders/')
        print(now_str(), '✅ https://mcpehub.org/shaders/')
    if title_db[5].strip() != all_title[5]:
        pe('https://mcpehub.org/textures/')
        print(now_str(), '✅ https://mcpehub.org/textures/')
    if title_db[6].strip() != all_title[6]:
        pe('https://mcpehub.org/maps/') 
        print(now_str(), '✅ https://mcpehub.org/maps/') 
         
    cur.execute("UPDATE TITLE SET (title_1,title_2,title_3,title_4,title_5,title_6,title_7) = (?,?,?,?,?,?,?)", all_title) 
    con.commit()
    print(now_str(), 'БД обновлена') 
    print(now_str(), '🚩 Публикация завершена') 
    
def random_time():
    rnumber = random.uniform(0.1, 10.9)
    print(f"{now_str()}⏳Ожидание: {rnumber:.2f} секунд")
    time.sleep(rnumber)  

def random_time2():
    rnumber = random.uniform(66000.1, 72000.9)
    print(f"{now_str()}⏳Ожидание следующей проверки: {rnumber:.2f} секунд")
    time.sleep(rnumber)  
    
def pe(URL):
    global data
    data = load_data()
    try:
        print(now_str(), '☑️Парсинг страницы:', URL)
        random_time()
        soup = get_soup(URL)
        if not soup:
            return
            
        title = soup.find("h2", class_="black medium").getText(strip=True) 
        post_about = (soup.find("p", class_="black regular").getText()).replace('....', '')
        URLPOST = soup.find("article", class_="col-xs-12 col-sm-4 col-md-6").find('a').get('href')
        
        random_time()
        soup2 = get_soup(URLPOST)
        if not soup2:
            return
            
        img_tag = soup2.find("div", class_="fullstory-content regular black").find('img')
        img = 'https://mcpehub.org' + img_tag.get('src') if img_tag else None
        try:
            versions = soup2.find("div", class_="block-list medium green").find_all('p')
            version_post = [p.getText() for p in versions]
        except:
            version_post = ['0']
            
        print(now_str(), '🎯Успешный парсинг страницы:', URL)
        version_teg_post = []
        for version in version_post:
            v = '#м' + (version[:4]).replace('.', '')
            if v not in version_teg_post:
                version_teg_post.append(v)  
        version_post = ', '.join(version_post)
        version_teg_post = ', '.join(version_teg_post)
        
        if URL == 'https://mcpehub.org/mods/':
            if data['values'][3] == 0:
                post_device = '📱Устройство телефон(мод)'
                channel_url = '@Iminemods'
                post_channel = f'[{icon_ivent}Канал по модам/шейдерам/картам{icon_ivent}](https://t.me/Iminemods)'
                post_text = f'{icon}{post_about}\n \n{post_device}\nВерсия: {version_post}\n \n{post_channel}' 
            else:
                post_device = f'{icon2}мод для майнкрафт пе'
                channel_url = '@minemob1'
                post_version = f'{icon2}Версия: {version_post}'
                post_channel = f'[{icon2_ivent}Канал по модам{icon2_ivent}](https://t.me/minemob1)'
                post_text = f'{post_device}\n{post_version}\n{icon2}{title}\n\n{post_about}\n\n Теги: {version_teg_post}\n{post_channel}'
            toggle_value(3)    
            
        elif URL == 'https://mcpehub.org/shaders/':
            if data['values'][4] == 0:
                post_device = '📱Устройство телефон(шейдер)'
                channel_url = '@Iminemods'
                post_channel = f'[{icon_ivent}Канал по модам/шейдерам/картам{icon_ivent}](https://t.me/Iminemods)'
                post_text = f'{icon}{post_about}\n \n{post_device}\nВерсия: {version_post}\n \n{post_channel}'
            else:
                post_device = f'{icon2}шейдер для майнкрафт пе'
                channel_url = '@shaders1'
                post_version = f'{icon2}Версия: {version_post}'
                post_channel = f'[{icon2_ivent}Канал по шейдерам{icon2_ivent}](https://t.me/shaders1)'
                post_text = f'{post_device}\n{post_version}\n{icon2}{title}\n{post_about}\n\n Теги: {version_teg_post}\n{post_channel}'
            toggle_value(4)    
            
        elif URL == 'https://mcpehub.org/textures/':  
            if data['values'][5] == 0:
                post_device = '📱Устройство телефон(текстурпак)' 
                channel_url = '@Iminemods'
                post_channel = f'[{icon_ivent}Канал по модам/шейдерам/картам{icon_ivent}](https://t.me/Iminemods)'
                post_text = f'{icon}{post_about}\n \n{post_device}\nВерсия: {version_post}\n \n{post_channel}'
            else:
                post_device = f'{icon2}текстурпак для майнкрафт пе'
                channel_url = '@shaders1'
                post_version = f'{icon2}Версия: {version_post}'
                post_channel = f'[{icon2_ivent}Канал по шейдерам{icon2_ivent}](https://t.me/shaders1)'
                post_text = f'{post_device}\n{post_version}\n{icon2}{title}\n{post_about}\n\n Теги: {version_teg_post}\n{post_channel}'
            toggle_value(5)
            
        elif URL == 'https://mcpehub.org/maps/':
            if data['values'][6] == 0:
                post_device = '📱Устройство телефон(карта)'
                channel_url = '@Iminemods'
                post_channel = f'[{icon_ivent}Канал по модам/шейдерам/картам{icon_ivent}](https://t.me/Iminemods)'
                post_text = f'{icon}{post_about}\n \n{post_device}\n \n{post_channel}'
            else:
                post_device = f'{icon2}карта для майнкрафт пе'
                channel_url = '@minemob2'
                post_channel = f'[{icon2_ivent}Канал по картам{icon2_ivent}](https://t.me/minemob2)'
                post_text = f'{post_device}\n{icon2}{title}\n{post_about}\n \n{post_channel}'
            toggle_value(6)    

        print(now_str(), f'Канал {channel_url}, {post_device}')
        markup = types.InlineKeyboardMarkup()
        btn_downl = types.InlineKeyboardButton(text="✔️Подробнее", url=URLPOST)
        markup.add(btn_downl)
        bot.send_photo(channel_url, img, post_text, reply_markup=markup, parse_mode='Markdown') 
        
        allfilesname = soup2.find('div', class_='item-content').find_all('span', class_='black medium') 
        allfilesurl = [a.get('href') for a in soup2.find("div", class_="item-content").find_all('a', class_="flex middle center green-bg medium white")]
        allfilesname = [span.getText().strip() for span in allfilesname]
        
        filterwords = ['(', ')', 'Скачать']
        for i in range(len(allfilesname)):
            for char in filterwords:
                allfilesname[i] = allfilesname[i].replace(char, '')
            allfilesname[i] = allfilesname[i].strip()
            
        allfilesurl = [u.replace("dlfile", "getfile") for u in allfilesurl]
            
        for i in range(len(allfilesurl)):
            response = fetch_url(allfilesurl[i], timeout=30)
            with open(allfilesname[i], 'wb') as file:
                file.write(response.content)
            with open(allfilesname[i], 'rb') as file:
                bot.send_document(channel_url, file)
            time.sleep(20)
            os.remove(allfilesname[i]) 
                   
    except Exception as e:
        print(now_str(), '❗️Ошибка при парсинге страницы❗️:', URL)
        print(traceback.format_exc())
        print(now_str(), '⬆️🔴Ошибка при парсинге страницы🔴⬆️:', URL)

def pc(URL):
    global data
    data = load_data()
    try:
        soup = get_soup(URL)
        if not soup:
            return
          
        img_post = soup.find("div", style="text-align:center;").find('img').get("src")
        
        version_near = soup.find('h2', class_='news__title').get_text()
        version_post = []
        version_teg_post = []
        version_split = version_near.split()
        
        i = 0
        for version_new in version_split:
            if version_new.startswith('[') and version_new.endswith(']'):
                version_post.append(version_new[1:-1])
                version_teg = version_post[i][:-1].replace(".", "")
                version_teg = ('#м' + version_teg) 
                
                if version_teg not in version_teg_post:
                    version_teg_post.append(version_teg)               
                i += 1        
        
        title_post = soup.find("div", style="text-align:justify;").getText()  
        url_post = soup.find('h2', class_='news__title').find('a').get('href')
        
        version_post = ', '.join(version_post)
        version_teg_post = ', '.join(version_teg_post)
        
        if URL == 'https://ru-minecraft.ru/mody-minecraft/':
            if data['values'][0] == 0:
                post_device = '💻Устройство ПК(мод)'
                channel_url = '@Iminemods'
                post_channel = f'[{icon_ivent}Канал по модам/шейдерам/картам{icon_ivent}](https://t.me/Iminemods)'
                post_text = f'{icon}{title_post}\n \n{post_device}\nВерсия: {version_post}\n \n{post_channel}'
            else:
                post_device = f'{icon2}мод для майнкрафт пк'
                channel_url = '@minemob1'
                post_version = f'{icon2}Версия: {version_post}'
                post_channel = f'[{icon2_ivent}Канал по модам{icon2_ivent}](https://t.me/minemob1)'
                post_text = f'{post_device}\n{post_version}\n{icon2}{title_post}\n \nТеги: {version_teg_post}\n{post_channel}'
            toggle_value(0)    
            
        elif URL == 'https://ru-minecraft.ru/mody-minecraft/shaders/':
            if data['values'][1] == 0:
                post_device = '💻Устройство ПК(шейдер)'
                channel_url = '@Iminemods'
                post_channel = f'[{icon_ivent}Канал по модам/шейдерам/картам{icon_ivent}](https://t.me/Iminemods)'
                post_text = f'{icon}{title_post}\n \n{post_device}\nВерсия: {version_post}\n \n{post_channel}'         
            else:
                post_device = f'{icon2}шейдеры для майнкрафт пк'
                channel_url = '@shaders1'
                post_version = f'{icon2}Версия: {version_post}'
                post_channel = f'[{icon2_ivent}Канал по шейдерам{icon2_ivent}](https://t.me/shaders1)'
                post_text = f'{post_device}\n{post_version}\n{icon2}{title_post}\n \nТеги: {version_teg_post}\n{post_channel}'
            toggle_value(1)         
            
        elif URL == 'https://ru-minecraft.ru/karty-dlja-minecraft/':
            if data['values'][2] == 0:
                post_device = '💻Устройство ПК(карта)'
                channel_url = '@Iminemods'
                post_channel = f'[{icon_ivent}Канал по модам/шейдерам/картам{icon_ivent}](https://t.me/Iminemods)'
                post_text = f'{icon}{title_post}\n \n{post_device}\nВерсия: {version_post}\n \n{post_channel}'
            else:
                post_device = f'{icon2}карта для майнкрафт пк'
                channel_url = '@minemob2'
                post_version = f'{icon2}Версия: {version_post}'
                post_channel = f'{icon2_ivent}[Канал по картам](https://t.me/minemob2)'
                post_text = f'{post_device}\n{post_version}\n{icon2}{title_post}\n \nТеги: {version_teg_post}\n{post_channel}'
            toggle_value(2)    

        print(now_str(), f'Канал {channel_url}, {post_device}')
        markup = types.InlineKeyboardMarkup()
        btn_downl = types.InlineKeyboardButton(text="✔️Подробнее", url=url_post)
        markup.add(btn_downl)
        bot.send_photo(channel_url, img_post, post_text, reply_markup=markup, parse_mode='Markdown')   
        
    except Exception as e:
        print(traceback.format_exc())
        
if __name__ == "__main__":
    while True:
        try:
            check()
        except Exception as e:
            print(now_str(), '🔴 Критическая ошибка в цикле check():')
            print(traceback.format_exc())
        random_time2()
