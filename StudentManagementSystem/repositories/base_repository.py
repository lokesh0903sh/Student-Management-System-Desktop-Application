"""
Shared repository utilities.

Phase 37: Centralizes SQLite connection handling for the repository layer.
"""

import sqlite3

from database.db import close_connection, get_connection
from exceptions import DatabaseError
from utils.app_logger import log_error


def run_query(operation, error_message="Unable to complete the database operation."):
    """
    Execute a database operation with connection lifecycle management.

    Args:
        operation: Callable receiving an open sqlite3 connection.
        error_message: Message wrapped in DatabaseError on sqlite3.Error.

    Returns:
        The return value from operation(connection).
    """
    connection = get_connection()
    try:
        return operation(connection)
    except sqlite3.IntegrityError:
        raise
    except sqlite3.Error as error:
        log_error(f"Repository database error: {error_message}", exc_info=error)
        raise DatabaseError(error_message) from error
    finally:
        close_connection(connection)
