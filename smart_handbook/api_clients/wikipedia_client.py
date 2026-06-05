import requests
from pip._internal.cli.cmdoptions import json
from requests import RequestException
from urllib.parse import quote


class WikipediaClient:
    """
    Клиент для взаимодействия с Wikipedia API.
    """

    BASE_URL = "https://ru.wikipedia.org/w/api.php"

    HEADERS = {
        "User-Agent": "Mozilla/5.0"
    }

    def make_request(self, params,url: str | None = None):
        """
        Внутренний метод для выполнения запроса к Wikipedia API.
        """
        response = requests.get(url, params=params, headers=self.HEADERS)
        return response



    def get_summary(self, term, lang="ru", chars=500):
        """
        Получает краткое содержание статьи из Wikipedia по заданному термину.

        Args:
            term: Термин для поиска.
            lang: Язык Wikipedia (например, 'ru' для русской, 'en' для английской).
            chars: Максимальное количество символов в кратком содержании.

        Returns:
            Краткое содержание статьи или None, если статья не найдена или произошла ошибка.
        """
        par = {
            'action': 'query',
            'format': 'json',
            'prop' : 'extracts',
            'exintro': 'True',
            'explaintext': 'True',
            'redirects': 1,
            'titles' : term
        }
        response = WikipediaClient.make_request(self, par, self.BASE_URL)
        if response.status_code == 200:
            if str(list((response.json()['query']['pages']).keys())[0]) == '-1': return None
            else:
                key = str(list((response.json()['query']['pages']).keys())[0])
                if 'extract' in (response.json()['query']['pages'][key]).keys():
                    return response.json()['query']['pages'][key]['extract']
                return None
        else:
            raise RequestException


    def get_full_article(self, term, lang="ru"):
        """
        Получает полный текст статьи из Wikipedia по заданному термину.

        Args:
            term: Термин для поиска.
            lang: Язык Wikipedia.

        Returns:
            Полный текст статьи или None.
        """
        params = {
            "action": "query",
            "format": "json",
            "prop": "extracts",
            "explaintext": "1",
            "redirects": "1",
            "titles": term,
        }
        response = WikipediaClient.make_request(self, params, url=self.BASE_URL)
        if response.status_code == 200:
            if str(list((response.json()['query']['pages']).keys())[0]) == '-1': return None
            else:
                key = str(list((response.json()['query']['pages']).keys())[0])
                if 'extract' in (response.json()['query']['pages'][key]).keys():
                    return response.json()['query']['pages'][key]['extract']
                return None
        else:
            return None

    def get_article_url(self, term: str, lang="ru"):
        """
        Получает прямую ссылку на статью Wikipedia по заданному термину.

        Args:
            term: Термин для поиска.
            lang: Язык Wikipedia.

        Returns:
            URL статьи или None.
        """
        if not term:
            return None
        encoded_term = quote(term.replace(" ", "_"))
        return f"https://{lang}.wikipedia.org/wiki/{encoded_term}"


