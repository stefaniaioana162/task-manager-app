import logging
from logging import Logger

logging.basicConfig(
    filename="task_manager.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger: Logger = logging.getLogger("task_manager")
