import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", 0))
DEVELOPER_USERNAME = os.getenv("DEVELOPER_USERNAME", "TexnoSMM")

API_ID = int(os.getenv("API_ID", 23448459))
API_HASH = os.getenv("API_HASH", "8c900f04cfb67cff233872a102cbb3ef")

SUPPORTED_LANGUAGES = ["uz", "ru", "en"]
DEFAULT_LANGUAGE = "uz"

HUMO_CARD_NUMBER = os.getenv("HUMO_CARD_NUMBER", "9860 1678 4378 3488")
HUMO_CARD_NAME = os.getenv("HUMO_CARD_NAME", "ABDULLO L.")
HUMO_CARD_BANK = os.getenv("HUMO_CARD_BANK", "HUMO") 