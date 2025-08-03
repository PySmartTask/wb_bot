import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, ConversationHandler
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import time
import os
from datetime import datetime
import re

# --- ВАЖНО: Замени на свой токен ---
TOKEN = 'ВАШ ТОКЕН'  # Получен от @BotFather

# --- Состояние разговора ---
STATE_WAITING_FOR_QUERY = 1

# --- Настройка логирования ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- Функция парсинга Wildberries.by ---
async def run_parser(query, min_rating=0.0):
    options = Options()
    options.add_argument("--headless")  # Скрыть браузер
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")

    try:
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => false});")
    except Exception as e:
        logger.error(f"❌ Ошибка запуска Chrome: {e}")
        return None

    try:
        url = f"https://www.wildberries.by/catalog/0/search.aspx?search={query}"
        driver.get(url)
        time.sleep(5)  # Ждём загрузки

        products = driver.find_elements(By.CLASS_NAME, "product-card")
        print(f"📦 Найдено товаров: {len(products)}")

        result = []

        for i, product in enumerate(products[:20]):
            try:
                # --- Название ---
                name = "Без названия"
                try:
                    link = product.find_element(By.CSS_SELECTOR, "a[href*='/detail.aspx']")
                    name = link.get_attribute("aria-label").strip()
                except:
                    try:
                        name_elem = product.find_element(By.CLASS_NAME, "product-card__name")
                        name = name_elem.text.strip()
                    except:
                        pass

                # --- Ссылка ---
                link_url = ""
                try:
                    href = product.find_element(By.CSS_SELECTOR, "a[href*='/detail.aspx']").get_attribute("href")
                    if href.startswith("/"):
                        link_url = "https://www.wildberries.by" + href
                    else:
                        link_url = href
                except:
                    link_url = ""

                # --- Рейтинг ---
                rating = 0.0
                try:
                    rating_elem = product.find_element(By.CLASS_NAME, "address-rate-mini")
                    rating_text = rating_elem.text.strip().replace(',', '.')
                    match = re.search(r'(\d+\.?\d*)', rating_text)
                    if match:
                        rating = float(match.group(1))
                except:
                    try:
                        # Резервный селектор
                        rating_elems = product.find_elements(By.CSS_SELECTOR, ".product-card__rating")
                        if rating_elems:
                            rating_text = rating_elems[0].text.strip().replace(',', '.')
                            match = re.search(r'(\d+\.?\d*)', rating_text)
                            if match:
                                rating = float(match.group(1))
                    except:
                        pass

                # --- Цена ---
                price = "Не указана"
                price_num = None
                try:
                    # Основной селектор: <ins class="price__lower-price red-price">26,02&nbsp;р.</ins>
                    price_elem = product.find_element(By.CSS_SELECTOR, "ins.price__lower-price")
                    price = price_elem.text.strip()
                    # Очистка: удаляем всё, кроме цифр и запятой
                    clean_price = ''.join(c for c in price if c.isdigit() or c in '.,')
                    clean_price = clean_price.replace(',', '.')
                    price_num = float(clean_price)
                except:
                    try:
                        # Резервный селектор: .price__current
                        price_elem = product.find_element(By.CSS_SELECTOR, ".price__current")
                        price = price_elem.text.strip()
                        clean_price = ''.join(c for c in price if c.isdigit() or c in '.,').replace(',', '.')
                        price_num = float(clean_price)
                    except:
                        pass

                # --- Фильтр по рейтингу ---
                if rating < min_rating:
                    continue

                result.append({
                    "Название": name,
                    "Цена": price,
                    "Рейтинг": rating,
                    "Ссылка": link_url,
                    "Цена_число": price_num
                })

            except Exception as e:
                logger.warning(f"⚠️ Ошибка при обработке товара {i}: {e}")
                continue

        driver.quit()

        if not result:
            return None

        # Обработка и сохранение
        df = pd.DataFrame(result)

        # Преобразуем 'Цена_число' в числовой тип
        df["Цена_число"] = pd.to_numeric(df["Цена_число"], errors='coerce')

        # Сортировка по возрастанию цены
        df = df.sort_values(by="Цена_число", ascending=True, na_position='last')

        # Убираем вспомогательный столбец
        df = df.drop(columns=["Цена_число"])

        # --- Автоматическое имя файла ---
        today = datetime.now().strftime("%d.%m.%Y")
        safe_query = "".join(c for c in query if c.isalnum() or c in "._- ").replace(" ", "_")
        filename = f"wb_{safe_query}_{today}.xlsx"

        # Сохранение в Excel
        try:
            df.to_excel(filename, index=False, engine='openpyxl')
            print(f"✅ Готово! Сохранено {len(df)} товаров в:")
            print(f"💾 {filename}")
            return filename
        except Exception as e:
            print(f"❌ Ошибка при сохранении: {e}")

    except Exception as e:
        logger.error(f"❌ Ошибка парсинга: {e}")
        driver.quit()
        return None

# --- Обработчики бота ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🛒 Привет! Я могу найти товары на Wildberries.by\n"
        "Отправь мне название товара, который хочешь найти:"
    )
    return STATE_WAITING_FOR_QUERY

async def handle_query(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.message.text.strip()
    await update.message.reply_text(f"🔍 Ищу товары по запросу: *{query}*", parse_mode='Markdown')
    await update.message.reply_text("🚀 Запускаю парсер... Это может занять 30-60 секунд.")

    filename = await run_parser(query, min_rating=0.0)

    if filename and os.path.exists(filename):
        await update.message.reply_text("✅ Готово! Отправляю файл...")
        with open(filename, 'rb') as f:
            await context.bot.send_document(update.message.chat_id, document=f, filename=os.path.basename(filename))
        os.remove(filename)  # Удаляем после отправки
    else:
        await update.message.reply_text("❌ Не удалось найти товары. Попробуй другое название.")

    # Готов к следующему запросу
    await update.message.reply_text("Хочешь найти что-то ещё? Просто отправь название.")

# --- Запуск бота ---
def main():
    app = Application.builder().token(TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={STATE_WAITING_FOR_QUERY: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_query)]},
        fallbacks=[]
    )

    app.add_handler(conv_handler)
    print("🤖 Бот запущен. Ожидает сообщения...")
    app.run_polling()

if __name__ == "__main__":
    main()