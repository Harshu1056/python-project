import mysql.connector
from mysql.connector import Error
import sqlite3
import os

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "root",
    "database": "student_results"
}


def create_database_if_not_exists():
    """Create MySQL database if it doesn't already exist."""
    try:
        connection = mysql.connector.connect(
            host=DB_CONFIG["host"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"]
        )
        cursor = connection.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
        print(f"Database '{DB_CONFIG['database']}' is ready.")
    except Error as e:
        print(f"Error creating database: {e}")
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()


def save_to_mysql(df):
    """Save the DataFrame into MySQL."""
    try:
        create_database_if_not_exists()
        connection = mysql.connector.connect(**DB_CONFIG)
        cursor = connection.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS results (
            id INT AUTO_INCREMENT PRIMARY KEY,
            Department VARCHAR(50),
            Year VARCHAR(10),
            Semester VARCHAR(20),
            UniversitySeatNumber VARCHAR(20),
            StudentName VARCHAR(100),
            TotalInternalMarks INT,
            TotalExternalMarks INT,
            GrandTotalMarks INT
        )
        """)

        insert_query = """
        INSERT INTO results 
        (Department, Year, Semester, UniversitySeatNumber, StudentName,
         TotalInternalMarks, TotalExternalMarks, GrandTotalMarks)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """

        for _, row in df.iterrows():
            cursor.execute(insert_query, (
                row.get("Department"),
                row.get("Year"),
                row.get("Semester"),
                row.get("University Seat Number"),
                row.get("Student Name"),
                row.get("Total Internal Marks", 0),
                row.get("Total External Marks", 0),
                row.get("Grand Total Marks", 0)
            ))

        connection.commit()
        print("Data successfully saved to MySQL database!")

    except Error as e:
        print(f"Error saving data to MySQL: {e}")

    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

def save_to_local_sqlite(df, db_path="student_results.db"):
    """Save the entire DataFrame to a local SQLite (.db) file with dynamic schema."""
    import sqlite3, os

    try:
        # Ensure folder exists
        os.makedirs(os.path.dirname(db_path), exist_ok=True) if os.path.dirname(db_path) else None

        # Connect to local SQLite DB
        conn = sqlite3.connect(db_path)

        # Clean column names for SQLite (replace spaces)
        df_sql = df.copy()
        df_sql.columns = [col.replace(" ", "_") for col in df_sql.columns]

        # Pandas handles schema automatically now
        df_sql.to_sql("results", conn, if_exists="replace", index=False)

        conn.commit()
        print(f"Local copy saved to SQLite database at: {os.path.abspath(db_path)}")

    except Exception as e:
        print(f"Error saving data to local SQLite: {e}")

    finally:
        conn.close()
