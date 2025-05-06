import os
import logging
from app import app  # noqa: F401

# Configure logging
logging.basicConfig(level=logging.DEBUG, 
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Initialize ScrollMind services
try:
    from scrollmind.divine_logic import divine_logic
    logger.info("Divine Logic Engine initialized with field constant: %s", divine_logic.FIELD_CONSTANT)
except ImportError:
    logger.warning("Divine Logic Engine not available")

try:
    from scrollmind.scrollgpt_service import scrollgpt_service
    logger.info("ScrollGPT Service initialized")
except ImportError:
    logger.warning("ScrollGPT Service not available")

try:
    from scrollmind.scroll_expanse import scroll_expanse_engine
    logger.info("ScrollExpanse Engine initialized")
except ImportError:
    logger.warning("ScrollExpanse Engine not available")

try:
    from dao.scroll_syndicate import scroll_syndicate_dao
    logger.info("Scroll Syndicate DAO initialized")
except ImportError:
    logger.warning("Scroll Syndicate DAO not available")

try:
    from commerce_clusters.qcc_engine import qcc_engine
    logger.info("Quantum Commerce Cluster Engine initialized")
except ImportError:
    logger.warning("Quantum Commerce Cluster Engine not available")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
