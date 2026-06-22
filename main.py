import os
import urllib
from fastapi import FastAPI

class ShortUrlMaintainer:
    
    def __init__(self, short_fqdn=None):
        self.url_long_to_short_mapping = {}
        self.url_short_to_long_mapping = {}
        if short_fqdn is None:
            self.short_fqdn = "y.x"
        else:
            self._short_fqdn = short_fqdn

        self.next_available_short_relative_path=[0]

    def find_next_avaiable_short_relative_path(self, next_available_path):
        short_path = self.generate_available_short_relative_path(next_available_path)
        self.increment_next_available_short_relative_path(next_available_path)

        return short_path

    def increment_next_available_short_relative_path(self, next_available_path):
        last_elem = len(next_available_path) - 1
        next_available_path[last_elem] += 1
        if next_available_path[last_elem] >= 62:
            next_available_path[last_elem] = 61
            next_available_path.append(0)        

    def generate_available_short_relative_path(self, next_available_path):
        path = ""
        for _, num in enumerate(next_available_path):
            if num >= 0 and num < 26:
                path += chr(num + int.from_bytes(b'a'))
            elif num >= 26 and num < 52:
                path += chr(num - 26 + int.from_bytes(b'A'))
            elif num >= 52 and num < 62:
                path += chr(num - 52 + int.from_bytes(b'0'))

        return path

    def generate_short_url(self, long_url):

        if (short_url:=self.url_long_to_short_mapping.get(long_url, None)) is not None:
            return short_url

        short_relative_url = self.find_next_avaiable_short_relative_path(self.next_available_short_relative_path)

        if self.url_long_to_short_mapping.get(long_url, None) is None:
            self.url_long_to_short_mapping[long_url] = short_url

        if self.url_short_to_long_mapping.get(short_url, None) is None:
            self.url_short_to_long_mapping[short_url] = long_url

        url = urllib.parse.urlsplit(long_url)
        return url._replace(path=short_relative_url).geturl()

    def find_long_url(self, short_url):
        return self.url_short_to_long_mapping.get(short_url, None)

    def find_short_url(self, long_url):
        return self.url_long_to_short_mapping.get(long_url, None)

url_mapper = ShortUrlMaintainer()

app = FastAPI()

@app.post("/short_url")
def get_short_url(long_url: str):
    return url_mapper.generate_short_url(long_url)
