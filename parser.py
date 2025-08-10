import requests
from bs4 import BeautifulSoup
import pandas as pd
from pathlib import Path
from urllib.parse import urljoin
import os

def parse_characteristics(url):
    """Парсит характеристики (HTML) с omoikiri.su + скачивает картинки"""
    try:
        r = requests.get(url)
        r.encoding = 'utf-8'
        soup = BeautifulSoup(r.text, "html.parser")
        title = soup.find("h1").get_text(strip=True) if soup.find("h1") else "Нет названия"
        
        attr_block = soup.find(id="product-attributes")
        characteristics_html = str(attr_block) if attr_block else "<p>Характеристики не найдены</p>"

        anchors = soup.select("div#product-gallery div#product-image a[rel=group]")
        if anchors:
            folder_path = Path(title)
            folder_path.mkdir(parents=True, exist_ok=True)
            for i, a_tag in enumerate(anchors, start=1):
                img_url = a_tag.get("href")
                if not img_url:
                    continue
                full_img_url = urljoin(url, img_url)
                try:
                    img_data = requests.get(full_img_url).content
                    img_ext = os.path.splitext(full_img_url)[1].split("?")[0]
                    img_name = f"{i}{img_ext if img_ext else '.jpg'}"
                    with open(folder_path / img_name, "wb") as f:
                        f.write(img_data)
                except Exception as e:
                    print(f"Ошибка при скачивании картинки {full_img_url}: {e}")
        else:
            print(f"Картинки не найдены для товара '{title}'")

        return title, characteristics_html

    except Exception as e:
        print(f"Ошибка при парсинге характеристик {url}: {e}")
        return "Ошибка", ""

def parse_description_new(url):
    """Парсит описание (HTML) с omoikiri.com.ru"""
    try:
        r = requests.get(url)
        r.encoding = 'utf-8'
        soup = BeautifulSoup(r.text, "html.parser")
        desc_block = soup.find("div", class_="col-xs-12 product-item-detail-description")
        description_html = str(desc_block) if desc_block else "<p>Описание не найдено</p>"
        return description_html
    except Exception as e:
        print(f"Ошибка при парсинге описания {url}: {e}")
        return "<p>Ошибка</p>"

def parse_sku(url):
    try:
        r = requests.get(url)
        r.encoding = 'utf-8'
        soup = BeautifulSoup(r.text, "html.parser")
        sku_span = soup.select_one("div.producttop  div.producttop__center  div.articul > span.sku-span")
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

    if len(links) % 4 != 0:
        print("⚠ В файле links.txt количество ссылок должно быть кратно 4 (характеристики, старая_описание, артикул, новое_описание).")
        return

    products_data = []

    for i in range(0, len(links), 4):
        char_url = links[i]
        # desc_url_old = links[i+1]  # Уже не используем
        sku_url = links[i+2]
        desc_url_new = links[i+3]

        title, characteristics_html = parse_characteristics(char_url)
        description = parse_description_new(desc_url_new)
        sku = parse_sku(sku_url)

        products_data.append({
            "Название": title,
            "Артикул": sku,
            "Описание": description,
            "Характеристики (HTML)": characteristics_html
        })

    base_filename = "products_rows"
    ext = ".xlsx"
    counter = 1
    while os.path.exists(f"{base_filename}{counter}{ext}"):
        counter += 1
    excel_filename = f"{base_filename}{counter}{ext}"

    df = pd.DataFrame(products_data)
    df.to_excel(excel_filename, index=False)
    print(f"✅ Парсинг завершён. Данные сохранены в файл '{excel_filename}'")

if __name__ == "__main__":
    main()
