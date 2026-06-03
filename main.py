import sys
import logging
from mcp.server.fastmcp import FastMCP


# ⚠️ CRITICAL: Configure logging to stderr to prevent JSON-RPC corruption
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stderr)]
)
logger = logging.getLogger("i2b2_mcp")


# Initialize FastMCP Server
mcp = FastMCP("i2b2_mcp_server")


@mcp.tool()
def load_concept_dictionary(file_path: str, project_id: str) -> str:
    """
    Ingests concept metadata into the i2b2 ETL system.

    Args:
        file_path: Absolute path to the CSV file containing the concept dictionary.
        project_id: The target i2b2 project identifier.

    Returns:
        A string detailing the success of the operation, or specific instructions if an error occurs.
    """
    try:
        logger.info(f"Attempting to load concept dictionary from {file_path}")

        # TODO: Implement actual i2b2-etl CLI/API call here
        # Example validation step:
        if not file_path.endswith('.csv'):
            return "Error: File format invalid. The concept dictionary must be a .csv file."

        return f"Success: Concept dictionary loaded from '{file_path}' into project '{project_id}'."
    except Exception as e:
        logger.error(f"Failed to load dictionary: {e}")
        return f"Error: Failed to process the file at {file_path}. Ensure the path is correct and the CSV is formatted with the required headers. Details: {str(e)}"


if __name__ == "__main__":
    logger.info("Starting i2b2 MCP Server...")
    mcp.run()