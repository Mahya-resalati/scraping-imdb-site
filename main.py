from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time
import pandas as pd
import re

service = Service("I:/Mahya/chromedriver-win64/chromedriver-win64/chromedriver.exe")


# Setup Chrome
driver = webdriver.Chrome(service=service)

# Open IMDb Top 250 page
url = "https://www.imdb.com/chart/top/"
driver.get(url)
driver.maximize_window()
time.sleep(3)


# Locate the main list
movies_container = driver.find_element(By.XPATH, '//ul[contains(@class,"ipc-metadata-list")]')
movies = movies_container.find_elements(By.XPATH, './/li[@class="ipc-metadata-list-summary-item"]')

titles = []
years = []
lengths = []
parental_guides = []
ratings = []
genres = []
directors = []
writers = []
stars = []
plots = []
all_gross_worldwide = []

for movie in movies:
    try:

        try:
            title = movie.find_element(By.XPATH, './/h3[contains(@class, "ipc-title__text")]').text
        except:
            title = "NaN"

        titles.append(title)


        try:
            metadata = movie.find_element(By.XPATH, './/div[contains(@class, "cli-title-metadata")]')
            metadata_items = metadata.find_elements(By.XPATH, './/span[contains(@class, "cli-title-metadata-item")]')

            year = metadata_items[0].text if len(metadata_items) > 0 else "NaN"
            length = metadata_items[1].text if len(metadata_items) > 1 else "NaN"
            guide = metadata_items[2].text if len(metadata_items) > 2 else "NaN"
        except:
            year = length = guide = "NaN"

        years.append(year)
        lengths.append(length)
        parental_guides.append(guide)


        try:
            rating = movie.find_element(By.XPATH, './/span[@class="ipc-rating-star--rating"]').text
        except:
            rating = "NaN"

        ratings.append(rating)


        # Open movie detail page
        link = movie.find_element(By.TAG_NAME, "a").get_attribute("href")
        driver.execute_script("window.open(arguments[0]);", link)
        driver.switch_to.window(driver.window_handles[1])
        time.sleep(2)

        container = driver.find_element(By.XPATH, '//section[@data-testid="hero-parent"]')


        try:
            genre_container = container.find_element(By.XPATH, './/div[@data-testid="interests"]')
            genre_elements = genre_container.find_elements(By.XPATH, './/span[@class="ipc-chip__text"]')
            genre = []
            for g in genre_elements:
                genre.append(g.text)
        except:
            genre = "NaN"

        genres.append(genre)


        try:
            plot = container.find_element(By.XPATH, './/p[@data-testid="plot"]').text
        except:
            plot = "NaN"

        plots.append(plot)


        try:
            cast_list_items = container.find_elements(By.XPATH, './/li[@data-testid="title-pc-principal-credit"]')

            director_elements = cast_list_items[0].find_elements(By.XPATH, './/a[contains(@class,"ipc-metadata-list-item__list-content-item")]') if len(cast_list_items) > 0 else "NaN"
            writer_elements = cast_list_items[1].find_elements(By.XPATH, './/a[contains(@class,"ipc-metadata-list-item__list-content-item")]') if len(cast_list_items) > 1 else "NaN"
            star_elements = cast_list_items[2].find_elements(By.XPATH, './/a[contains(@class,"ipc-metadata-list-item__list-content-item")]') if len(cast_list_items) > 2 else "NaN"

            director = []
            for d in director_elements:
                director.append(d.text)

            writer = []
            for w in writer_elements:
                writer.append(w.text)

            star = []
            for s in star_elements:
                star.append(s.text)


        except:
            director = "NaN"
            writer = "NaN"
            star = "NaN"

        directors.append(director)
        writers.append(writer)
        stars.append(star)


        try:
            gross_worldwide_container = driver.find_element(By.XPATH, '//li[@data-testid="title-boxoffice-cumulativeworldwidegross"]')
            gross_worldwide = gross_worldwide_container.find_element(By.XPATH, './/span[@class="ipc-metadata-list-item__list-content-item ipc-btn--not-interactable"]').text
        except:
            gross_worldwide = "NaN"

        all_gross_worldwide.append(gross_worldwide)


        # Close the tab
        driver.close()
        driver.switch_to.window(driver.window_handles[0])


    except Exception as e:
        driver.switch_to.window(driver.window_handles[0])
        continue

driver.quit()


data_dict = {
    "title": titles,
    "year": years,
    "length(min)": lengths,
    "parental_guide": parental_guides,
    "rating": ratings,
    "genre": genres,
    "director": directors,
    "writer": writers,
    "stars": stars,
    "gross_worldwide": all_gross_worldwide,
    "plot": plots
}

imdb_df = pd.DataFrame(data_dict)


def convert_runtime_to_minutes(runtime_str):
    hours = 0
    minutes = 0

    # Check for hours
    h_match = re.search(r'(\d+)h', runtime_str)
    if h_match:
        hours = int(h_match.group(1))

    # Check for minutes
    m_match = re.search(r'(\d+)m', runtime_str)
    if m_match:
        minutes = int(m_match.group(1))

    return (hours * 60) + minutes


try:
    # Apply the function to the 'runtime_str' column
    imdb_df['length(min)'] = imdb_df['length(min)'].apply(convert_runtime_to_minutes)
except:
    imdb_df['length(min)'] = imdb_df['length(min)']


try:
    imdb_df['gross_worldwide'] = imdb_df['gross_worldwide'].str.replace(r'[,$]', '', regex=True).astype(float)
except:
    imdb_df['gross_worldwide'] = imdb_df['gross_worldwide']


try:
    imdb_df['title'] = imdb_df['title'].str.replace(r'\d.', '', regex=True)
except:
    imdb_df['title'] = imdb_df['title']


imdb_df.to_csv("imdb_250_top_movies_modified.csv", index=False)







