import requests
from selenium import webdriver
import time

# Test avec requests
url = "https://www.cabinetguezelle.com"
print(f"Test de {url}")

# Test 1: Avec requests (simple)
print("\n=== Test avec requests ===")
try:
    response = requests.head(url, timeout=5)
    print(f"Status code: {response.status_code}")
    print(f"Headers: {dict(response.headers)}")
except Exception as e:
    print(f"Erreur requests: {e}")

# Test 2: Avec requests + headers navigateur
print("\n=== Test avec requests + headers navigateur ===")
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'fr-FR,fr;q=0.9,en;q=0.8',
    'Accept-Encoding': 'gzip, deflate',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
}
try:
    response = requests.get(url, headers=headers, timeout=10)
    print(f"Status code: {response.status_code}")
    print(f"Content length: {len(response.text)}")
    print(f"Title dans le contenu: {'Cabinet Guezelle' in response.text}")
except Exception as e:
    print(f"Erreur requests avec headers: {e}")

# Test 3: Avec Selenium (navigateur réel)
print("\n=== Test avec Selenium ===")
try:
    driver = webdriver.Chrome()
    driver.get(url)
    time.sleep(3)  # Attendre le chargement
    print(f"Titre de la page: {driver.title}")
    print(f"URL actuelle: {driver.current_url}")
    print(f"Page chargée: {len(driver.page_source)} caractères")
    driver.quit()
except Exception as e:
    print(f"Erreur Selenium: {e}")