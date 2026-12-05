import requests
from src.config import RAW_DIR


SUBREDDITS = [
    'tifu', 'explainlikeimfive', 'WritingPrompts', 'changemyview', 'LifeProTips',
    'todayilearned', 'science', 'askscience', 'ifyoulikeblank', 'Foodforthought',
    'IWantToLearn', 'bestof', 'IAmA', 'socialskills', 'relationship_advice',
    'philosophy', 'YouShouldKnow', 'history', 'books', 'Showerthoughts',
    'personalfinance', 'buildapc', 'EatCheapAndHealthy', 'boardgames', 'malefashionadvice',
    'femalefashionadvice', 'scifi', 'Fantasy', 'Games', 'bodyweightfitness',
    'SkincareAddiction', 'podcasts', 'suggestmeabook', 'AskHistorians', 'gaming',
    'DIY', 'mildlyinteresting', 'sports', 'space', 'gadgets',
    'Documentaries', 'GetMotivated', 'UpliftingNews', 'technology', 'Fitness',
    'travel', 'lifehacks', 'Damnthatsinteresting', 'gardening', 'programming',
]
API_URL = "https://huggingface.co/api/datasets/HuggingFaceGECLM/REDDIT_comments/parquet/default/"


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for subreddit in SUBREDDITS:
        path = RAW_DIR / f"{subreddit}_0.parquet"
        if path.exists():
            print(f"Уже скачан: {path.name}")
            continue

        response = requests.get(API_URL + subreddit, timeout=60)
        response.raise_for_status()
        url = response.json()[0]
        temporary = path.with_suffix(".part")
        with requests.get(url, stream=True, timeout=60) as response:
            response.raise_for_status()
            with temporary.open("wb") as file:
                for chunk in response.iter_content(chunk_size=1024 * 1024):
                    file.write(chunk)
        temporary.replace(path)
        print(f"Скачан: {path.name}")


if __name__ == "__main__":
    main()
