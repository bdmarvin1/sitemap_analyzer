import requests
import pandas
from bs4 import BeautifulSoup
import sys
import time

if len(sys.argv) > 1:
    first_arg = sys.argv[1]
    print(f"The sitemap we'll be checking is {first_arg}")
else:
    print("No parameter provided. Exiting.")
    exit()

SITEMAP_URL = first_arg
user_agent = "Mozilla/5.0 (Linux; Android 6.0.1; Nexus 5X Build/MMB29P) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/W.X.Y.Z Mobile Safari/537.36 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"

response = None
attempts = 0

while response is None or response.status_code != 200:
    try:
        print(f"Attempting to call {SITEMAP_URL}...")
        response = requests.get(SITEMAP_URL, headers={"User-Agent": user_agent}, timeout=10)
        
        if response.status_code != 200:
            print(f"Status: {response.status_code}. Retrying in 5 seconds...")
            time.sleep(5)
            attempts += 1
            if attempts >= 5:
                print("Max attempts reached. Exiting.")
                exit()
            
    except requests.exceptions.RequestException as e:
        print(f"Connection error: {e}. Retrying...")
        time.sleep(5)
        attempts += 1
        if attempts >= 5:
            print("Max attempts reached. Exiting.")
            exit()

print("Success! Resource found.")

soup = BeautifulSoup(response.content, "xml")
print("Parsing XML with bs4...")

urls = []
try:
    for item in soup.find_all('url'):
      url = {
          "loc": item.loc.text,
          "lastmod": item.lastmod.text if item.lastmod else None,
          "changefreq": item.changefreq.text if item.changefreq else None,
          "priority": item.priority.text if item.priority else None
      }
      urls.append(url)
except:
    print(f"{SITEMAP_URL} doesn't appear to be a valid sitemap :(")
    exit()

print("Some sitemap examples:")
print(urls[0])
print(urls[1] if urls[1] else '')

domain_regex = '^(?:https?://)?(?:[^@/\n]+@)?(?:www.)?([^:/\n?]+)'

df = pandas.DataFrame(urls)

domain = df["loc"].str.extract(domain_regex).iat[0,0]

print(f'Domain: {domain}')

replace1 = r'(http)?s?://(www.)?' + domain

df['category'] = df['loc'].str.replace(replace1,'',regex=True)
df['category'] = df['category'].str.split('/').str[1]

categories = df['category'].value_counts()

filtered_categories = categories[categories > 1]

print("Category by raw count:")
print(filtered_categories)

categories_pcts = filtered_categories / categories.sum() * 100

print("Category by percentage of entire site:")
print(categories_pcts)
