import requests
import time
import csv
import random
import concurrent.futures
from bs4 import BeautifulSoup

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9"
}

MAX_TRABALHADORES = 10

def inicializar_csv():
    with open("movies.csv", mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["Título", "Data de Lançamento", "Nota", "Sinopse"])

def extract_movie_details(movie_link):
    time.sleep(random.uniform(0, 0.2))
    response = requests.get(movie_link, headers=headers, timeout=20)
    movie_soup = BeautifulSoup(response.content, "html.parser")

    detail_container = movie_soup.find("section", attrs={"data-testid": "movie-detail"})
    if detail_container is None:
        print(f"Detalhe do filme não encontrado: {movie_link}")
        return

    title_tag = detail_container.find(attrs={"data-testid": "movie-title"})
    release_tag = detail_container.find(attrs={"data-testid": "movie-release"})
    rating_tag = detail_container.find(attrs={"data-testid": "movie-rating"})
    synopsis_tag = detail_container.find(attrs={"data-testid": "movie-synopsis"})

    title = title_tag.get_text(strip=True) if title_tag else None
    date = release_tag.get_text(strip=True).replace("Lançamento:", "").strip() if release_tag else None
    rating = rating_tag.get_text(strip=True).replace("Nota:", "").strip() if rating_tag else None
    plot_text = synopsis_tag.get_text(strip=True).replace("Sinopse:", "").strip() if synopsis_tag else None

    if all([title, date, rating, plot_text]):
        with open("movies.csv", mode="a", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            print(f"[Coletado] {title}")
            writer.writerow([title, date, rating, plot_text])

def obter_links_dos_filmes():
    popular_movies_url = "https://havokkmorands.github.io/movie-catalog/"
    response = requests.get(popular_movies_url, headers=headers, timeout=20)
    soup = BeautifulSoup(response.content, "html.parser")
    
    container = soup.find("section", attrs={"data-testid": "movies-list"})
    if container is None:
        return []

    movies_table = container.find_all("article", attrs={"data-testid": "movie-item"})
    movie_links = []

    for movie in movies_table:
        a_tag = movie.find("a", attrs={"data-testid": "movie-link"}, href=True)
        if a_tag:
            movie_links.append("https://havokkmorands.github.io/" + a_tag["href"])
            
    return movie_links


# FUNÇÕES COMPARATIVAS

def modo_single_thread(movie_links):
    print("\n--- TESTE COM APENAS UMA THREAD (SEQUENCIAL) ---")
    inicializar_csv()
    
    for link in movie_links:
        extract_movie_details(link)

def modo_multithreading(movie_links):
    print("\n--- TESTE COM MULTITHREADING (CONCORRENTE) ---")
    inicializar_csv()
    
    trabalhadores = min(MAX_TRABALHADORES, len(movie_links))
    with concurrent.futures.ThreadPoolExecutor(max_workers=trabalhadores) as executor:
        executor.map(extract_movie_details, movie_links)

def modo_multiprocessing(movie_links):
    print("\n--- TESTE COM MULTIPROCESSING (PARALELO) ---")
    inicializar_csv()
    
    trabalhadores = min(MAX_TRABALHADORES, len(movie_links))
    with concurrent.futures.ProcessPoolExecutor(max_workers=trabalhadores) as executor:
        executor.map(extract_movie_details, movie_links)



# FUNÇÃO DE EXTRAÇÃO COM TESTES

def main():
    movie_links = obter_links_dos_filmes()
    print(f"Total de filmes encontrados: {len(movie_links)}")
    
    if not movie_links:
        print("Nenhum link encontrado. Abortando.")
        return

    start_time = time.time()
    
    #modo_single_thread(movie_links)
    #modo_multithreading(movie_links)
    modo_multiprocessing(movie_links)

    end_time = time.time()
    print(f"\n[FIM] Tempo total de execução deste modo: {end_time - start_time:.2f} segundos")


if __name__ == "__main__":
    main()