from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import random

def random_sleep(a, b):
    time.sleep(random.uniform(a, b))

def human_typing(element, text):
    for char in text:
        element.send_keys(char)
        time.sleep(random.uniform(0.1, 0.3))

# driver açıldıktan sonra consent popup kontrolü ve tıklama fonksiyonu
def click_consent_if_present(driver):
    try:
        # 5 saniyeye kadar consent banner görünmesini bekle
        consent_root = WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.CLASS_NAME, "fc-consent-root"))
        )
        if consent_root.is_displayed():
            # consent butonunu bul
            consent_button = consent_root.find_element(By.CSS_SELECTOR, "button.fc-button.fc-cta-consent.fc-primary-button")
            consent_button.click()
            print("Cookie consent butonuna tıklandı.")
    except:
        # Eğer banner yoksa veya timeout olursa buraya düşer, sessiz geç
        print("Consent banner bulunamadı veya zaten kapalı.")

def set_user_agent(options, user_agent=None):
    # Eğer parametre verilmemişse popüler bir gerçek user agent kullan
    if not user_agent:
        user_agent = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36")
    options.add_argument(f"user-agent={user_agent}")

def parse_kupon_info(kupon_div):
    kupon_info = {}

    # Kupon tutarı (örneğin: "50 TL indirim")
    try:
        # "TL indirim" veya "indirim" kelimesini içeren span'ı bul
        indirim_span = kupon_div.find_element(
            By.XPATH, ".//span[contains(normalize-space(), 'indirim')]"
        )

        # Parent div içindeki tüm span'ları al
        parent_div = indirim_span.find_element(By.XPATH, "./..")
        spans = parent_div.find_elements(By.TAG_NAME, "span")

        if len(spans) >= 2:
            # Örn: ["%10", "indirim"] veya ["50", "TL indirim"]
            kupon_info["kupon_tutari"] = spans[0].text.strip() + " " + spans[1].text.strip()
        else:
            kupon_info["kupon_tutari"] = indirim_span.text.strip()
    except Exception as e:
        #print("Kupon tutarı alınamadı:", e)
        kupon_info["kupon_tutari"] = None


    # Alt limit (örneğin: "Alt limit: 250 TL")
    try:
        alt_limit_div = kupon_div.find_element(By.XPATH, ".//div[contains(text(), 'Alt limit')]")
        kupon_info["alt_limit"] = alt_limit_div.text.strip()

        # "Alt limit: " kısmını kaldır
        kupon_info["alt_limit"] = kupon_info["alt_limit"].replace("Alt limit: ", "").strip()
    except:
        kupon_info["alt_limit"] = None

    # Geçerlilik tarihi (örneğin: "31.07.2025")
    try:
        gecerlilik_raw = kupon_div.find_element(
            By.XPATH, ".//span[contains(text(), 'tarihine kadar geçerlidir')]/.."
        ).text
        tarih = gecerlilik_raw.split("tarihine")[0].strip()
        kupon_info["gecerlilik_tarihi"] = tarih
    except:
        kupon_info["gecerlilik_tarihi"] = None

    # Açıklama (sondaki metinli div)
    try:
        all_text_divs = kupon_div.find_elements(By.XPATH, ".//div[string-length(text()) > 0]")
        son_div = all_text_divs[-1] if all_text_divs else None
        kupon_info["aciklama"] = son_div.text.strip() if son_div else None
    except:
        kupon_info["aciklama"] = None

    return kupon_info