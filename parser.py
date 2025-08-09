import requests
from bs4 import BeautifulSoup
import pandas as pd

def parse_characteristics(url):
    """Парсит характеристики (HTML) с omoikiri.su"""
    try:
        r = requests.get(url)
        r.encoding = 'utf-8'
        soup = BeautifulSoup(r.text, "html.parser")
        title = soup.find("h1").get_text(strip=True) if soup.find("h1") else "Нет названия"
        attr_block = soup.find(id="product-attributes")
        characteristics_html = str(attr_block) if attr_block else "<p>Характеристики не найдены</p>"
        return title, characteristics_html
    except Exception as e:
        print(f"Ошибка при парсинге характеристик {url}: {e}")
        return "Ошибка", ""

def parse_description(url):
    """Парсит описание с omoikiri-shop.ru"""
    try:
        r = requests.get(url)
        r.encoding = 'utf-8'
        soup = BeautifulSoup(r.text, "html.parser")
        desc_block = soup.find("div", class_="us-product-description-cont")
        description = desc_block.get_text(strip=True) if desc_block else "Описание не найдено"
        return description
    except Exception as e:
        print(f"Ошибка при парсинге описания {url}: {e}")
        return "Ошибка"

def parse_sku(url):
    """Парсит артикул с omoikiri.net"""
    try:
        r = requests.get(url)
        r.encoding = 'utf-8'
        soup = BeautifulSoup(r.text, "html.parser")
        # Твой CSS-селектор для артикула — проверь, он может отличаться, вот пример:
        sku_span = soup.select_one("div.producttop  div.producttop__center  div.articul  span.sku-span")
        sku = sku_span.get_text(strip=True) if sku_span else "Артикул не найден"
        return sku
    except Exception as e:
        print(f"Ошибка при парсинге артикула {url}: {e}")
        return "Ошибка"

def main():
    try:
        with open("links.txt", "r", encoding="utf-8") as f:
            links = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        print("Файл links.txt не найден!")
        return

    if len(links) % 3 != 0:
        print("⚠ В файле links.txt количество ссылок должно быть кратно 3 (характеристики, описание, артикул).")
        return

    products_data = []

    for i in range(0, len(links), 3):
        char_url = links[i]       # первая ссылка — характеристики
        desc_url = links[i + 1]   # вторая ссылка — описание
        sku_url = links[i + 2]    # третья ссылка — артикул

        title, characteristics_html = parse_characteristics(char_url)
        description = parse_description(desc_url)
        sku = parse_sku(sku_url)  # получаем артикул с третьей ссылки

        products_data.append({
            "Название": title,
            "Артикул": sku,
            "Описание": description,
            "Характеристики (HTML)": characteristics_html
        })

    df = pd.DataFrame(products_data)
    excel_filename = "products_rows.xlsx"
    df.to_excel(excel_filename, index=False)
    print(f"✅ Парсинг завершён. Данные сохранены в файл '{excel_filename}'")

if __name__ == "__main__":
    main()
