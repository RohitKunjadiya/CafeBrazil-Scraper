import re
import json
import requests
from bs4 import BeautifulSoup


class Scraper:
    def __init__(self, url):
        self.url = url

    def fetch(self):
        try:
            response = requests.get(self.url)
            return response.text
        except requests.exceptions.RequestException as e:
            print(f"Error fetching {self.url}: {e}")
            return None


class Parser:
    def __init__(self, html):
        self.soup = BeautifulSoup(html, 'html.parser')

    def extract_data(self):
        locations = self.soup.select('[class="wp-block-list"] li strong a')

        location = [name.text for name in locations]
        urls = [url['href'] for url in locations]

        data_list = list()

        i = 0
        for url in urls:
            data_dict = dict()
            print(url)
            res = requests.get(url)

            sp = BeautifulSoup(res.text, 'html.parser')

            data_dict['url'] = urls[i]
            data_dict['location'] = location[i]
            data_dict['image'] = sp.select_one('figure a')['href']  
            data_dict['menu'] = sp.select_one("p[class*='has-text-align'] > strong").text
            data_dict['item-1'] = sp.select('p[class="has-text-align-center"]')[0].text.strip('visit menu')
            data_dict['item-2'] = sp.select('p[class="has-text-align-center"]')[1].text.strip('visit menu')

            json_data = json.loads(sp.find('script', class_='saswp-custom-schema-markup-output').text)
            data_dict['address'] = json_data['address']['streetAddress']
            data_dict['city '] = json_data['address']['addressLocality']
            data_dict['state'] = json_data['address']['addressRegion']
            data_dict['postal_code'] = json_data['address']['postalCode']

            data_dict['mobile'] = sp.find('p', string=re.compile('PH')).text.strip('PH: ')
            data_dict['timing'] = sp.select_one('p[class="has-text-color"]').text.split(':')[1]
            data_dict['alcohol_location'] = sp.find(string=re.compile('Alcohol Served At This Location'))
            data_dict['directions'] = sp.select_one('a[href*= "maps/place"]')['href']
            data_dict['delivery'] = sp.select_one('a[href*= "delivery"]')['href']
            data_dict['pickup'] = sp.select_one('a[href*= "pickup"]')['href']
            data_dict['about'] = sp.find('strong', string='About Us').next_element.next_element.next_element

            i += 1

            data_list.append(data_dict)
        
        return data_list
    
    def scrape_page(url):
        scraper = Scraper(url)
        html = scraper.fetch()
        if html:
            parser = Parser(html)
            return parser.extract_data()
        return []

base_url = "https://cafebrazil.com/locations/"
locations_data = Parser.scrape_page(base_url)

with open('location_data.json', 'w') as f:
    json.dump(locations_data, f, indent=4)