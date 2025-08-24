import scrapy
import logging
from scrapy.crawler import CrawlerProcess
import os
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse
import re

class BookingSpider(scrapy.Spider):
    name = "bookie"
    lieux = ["Mont Saint Michel", 
             "St Malo", "Bayeux", "Le Havre", "Rouen", "Paris", "Amiens",
             "Lille", "Strasbourg", "Château du Haut-Kœnigsbourg", "Colmar", "Eguisheim",
             "Besancon", "Dijon", "Annecy", "Grenoble", "Lyon", "Gorges du Verdon"
    ]

    # Set pour éviter les doublons basés sur les URLs d’hôtels
    visited_urls = set()

    def start_requests(self):
        base_url = 'https://www.booking.com/searchresults.fr.html?'

        for lieu in self.lieux:
            url = f"{base_url}ss={lieu.replace(' ', '%20')}"
            print(f'Generated URL: {url}')
            yield scrapy.Request(url=url, callback=self.parse, meta={'lieu': lieu, 'offset': 0})

    def parse(self, response):
        logging.info('Search done !')
        logging.info(response.url)

        hotels = response.xpath('//*[@id="bodyconstraint-inner"]/div[2]/div/div[2]/div[3]/div[2]/div[2]/div[3]/div')
        
        for hotel in hotels:
            hotel_name = hotel.xpath('div[1]/div[2]/div/div/div[1]/div/div[1]/div/h3/a/div[1]/text()').get()
            hotel_link = hotel.xpath('div[1]/div[2]/div/div/div[1]/div/div[1]/div/h3/a/@href').get()
            summary = hotel.xpath('div[1]/div[2]/div/div/div[1]/div/div[3]/text()').get()
            
            # Convertir le score en flottant, en extrayant uniquement les chiffres
            score_text = hotel.xpath('div[1]/div[2]/div/div/div[2]/div/div[1]/a/span/div/div[1]/div/text()').get()
            if score_text:
                
                try:
        # Trouver un nombre flottant (par exemple : 8.5)
                    match = re.search(r"\d+(\.\d+)?", score_text)
                    if match:
                        score = float(match.group())  # Extraire et convertir en float
                    else:
                        score = None
                except ValueError:
                    print(f"Error converting score_text: {score_text}")
                    score = None
            else:
                score = None

            if hotel_link:
                full_link = response.urljoin(hotel_link)
                
                # Évite les duplications en vérifiant les URLs déjà visitées
                if full_link not in self.visited_urls:
                    self.visited_urls.add(full_link)
                    yield scrapy.Request(url=full_link, callback=self.parse_hotel, 
                                         meta={'name': hotel_name, 'summary': summary, 'score': score, 'lieu': response.meta['lieu']})

        # Gestion pagination
        url = response.url
        parsed_url = urlparse(url)
        query_params = parse_qs(parsed_url.query)

        offset = int(query_params.get('offset', [0])[0]) + 25  #scrapp de la première page, offset =0, scrap de la deuxième, offset = 25, etc.
        query_params['offset'] = offset
        new_query = urlencode(query_params, doseq=True)

        next_page_url = urlunparse(parsed_url._replace(query=new_query))

        # Condition d’arrêt pour éviter de scraper trop de pages
        if offset < 50:
            yield scrapy.Request(url=next_page_url, callback=self.parse, meta={'offset': offset, 'lieu': response.meta['lieu']})
        else:
            logging.info('No more results to load. Terminating crawling process.')

    def parse_hotel(self, response):
        latlng = response.xpath('//a[@id="hotel_header"]/@data-atlas-latlng').get()
        if not latlng:
            latlng = response.xpath('//*[@id="map_trigger_header"]/@data-atlas-latlng').get()
        
        if latlng:
            latitude, longitude = map(float, latlng.split(','))
        else:
            latitude, longitude = None, None

        yield {
            'name': response.meta['name'],
            'latitude': latitude,
            'longitude': longitude,
            'url': response.url,
            'summary': response.meta['summary'],
            'score': response.meta['score'],
            'lieu': response.meta['lieu']
        }

filename = "hotels_final2.json"
if filename in os.listdir('Project_KAYAK/'):
    os.remove('Project_KAYAK/' + filename)

process = CrawlerProcess(settings={
    'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:90.0) Gecko/20100101 Firefox/90.0',
    'COOKIES_ENABLED': True,
    'LOG_LEVEL': logging.INFO,
    "FEEDS": {
        'Project_KAYAK/' + filename: {"format": "json", "encoding":"utf-8"},
    },
    'AUTOTHROTTLE_ENABLED': True,  
    'AUTOTHROTTLE_START_DELAY': 5.0,
    'AUTOTHROTTLE_MAX_DELAY': 10.0, 
    'AUTOTHROTTLE_TARGET_CONCURRENCY': 1.0,
    'AUTOTHROTTLE_DEBUG': True,
})

process.crawl(BookingSpider)
process.start()
