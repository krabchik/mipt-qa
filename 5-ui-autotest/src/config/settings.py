import os

from dotenv import load_dotenv


load_dotenv()


class Settings:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            instance = super().__new__(cls)
            instance.base_url = os.getenv("BASE_URL", "http://www.uitestingplayground.com")
            instance.timeout = int(os.getenv("TIMEOUT", "10000"))
            cls._instance = instance
        return cls._instance


settings = Settings()
