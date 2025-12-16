import psycopg2
from psycopg2.extras import DictCursor
from contextlib import contextmanager

@contextmanager
def get_cursor(commit: bool):
    """
    Context manager that yields a cursor.
    Handles connection, commit/rollback, and cleanup.
    """
    conn = None
    cursor = None
    
    try:
        conn = psycopg2.connect(
            dbname="url-shortener",
            user="postgres",
            password="password",
            host="localhost",
            port="5433"
        )
        cursor = conn.cursor(cursor_factory=DictCursor)
        
        yield cursor  # Give cursor to caller
        
        # After caller is done, commit if requested
        if commit:
            conn.commit()
            
    except psycopg2.OperationalError as e:
        print(f"Connection error: {e}")
        raise
    except psycopg2.DatabaseError as e:
        print(f"Database error: {e}")
        if conn:
            conn.rollback()
        raise
    finally:
        # Cleanup - always runs
        if cursor:
            cursor.close()
        if conn:
            conn.close()