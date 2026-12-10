import logging
import os
from config import DATA_DIR

logging.basicConfig(
    filename=os.path.join(DATA_DIR, "error.log"),
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
log = logging.getLogger("library")