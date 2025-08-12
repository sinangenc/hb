import csv
import json

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

from func import *

JWT_TOKEN = ""

# Chrome secenekleri
options = Options()

# Headless mod / Tarayici gorunmesin
options.add_argument("--headless=new")
options.add_argument("--window-size=1920,1080")
options.add_experimental_option("excludeSwitches", ["enable-automation"])
options.add_experimental_option('useAutomationExtension', False)

# User-Agent degistirme
set_user_agent(options)

# Driver baslat
service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service, options=options)

# WebDriver tespit engelle
driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
    "source": """
    Object.defineProperty(navigator, 'webdriver', {
        get: () => undefined
    })
    """
})

wait = WebDriverWait(driver, 15)  # max 15sn bekle

try:
    driver.get("https://www.hepsiburada.com/")
    time.sleep(3)

    # set JWT
    driver.add_cookie({
        'name': 'jwt',
        'value': JWT_TOKEN,
        'domain': '.hepsiburada.com',
        'path': '/',
    })

    driver.get("https://kuponlarim.hepsiburada.com/")
    #time.sleep(5)

    # Sayfanin ortasina ve sonuna scroll yap -> yüklemeyi trigger etmek icin
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight / 2);")
    time.sleep(1)
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(2)

    # <h1> ve sonrasindaki divleri bekel
    h1_element = wait.until(EC.presence_of_element_located((By.TAG_NAME, "h1")))
    h1_next_div = h1_element.find_element(By.XPATH, "following-sibling::div")
    inner_divs = h1_next_div.find_elements(By.XPATH, "./div")

    if len(inner_divs) < 2:
        #with open("h1_next_div.txt", "w", encoding="utf-8") as f:
        #    f.write(h1_next_div.get_attribute("outerHTML"))
        raise Exception("İkinci <div> bulunamadı. #Div: " + str(len(inner_divs)))

    second_div = inner_divs[1]
    first_inner_div = second_div.find_element(By.TAG_NAME, "div")
    kupon_container = first_inner_div.find_element(By.TAG_NAME, "div")
    kuponlar = kupon_container.find_elements(By.XPATH, "./div")

    print(f"Toplam kupon sayisi: {len(kuponlar)}\n")

    kupon_bilgileri = []
    for kupon in kuponlar:
        bilgi = parse_kupon_info(kupon)
        kupon_bilgileri.append(bilgi)

    # JSON ciktisi
    print(json.dumps(kupon_bilgileri, ensure_ascii=False, indent=2))

    # CSV ciktisi
    with open("kuponlar.csv", "w", newline="", encoding="utf-8") as csvfile:
        if kupon_bilgileri:
            fieldnames = kupon_bilgileri[0].keys()
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(kupon_bilgileri)

    print("İslem tamamlandi...")

finally:
    driver.quit()
