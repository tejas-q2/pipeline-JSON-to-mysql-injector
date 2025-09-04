import mysql.connector
import json
import logging
import traceback

TABLE_NAME = "student_data"  # Use your actual table name

def create_database(db_conn):
    print("Creating table if not exists...")  # Debug
    cursor = db_conn.cursor()
    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
            id INT AUTO_INCREMENT PRIMARY KEY,
            data JSON
        )
    """)
    db_conn.commit()
    cursor.close()
    print("Table check/creation done.")  # Debug

def insert_data(db_conn, unified_data):
    print("insert_data called")  # Debug
    cursor = db_conn.cursor()
    try:
        print("DB Insert:", json.dumps(unified_data))  # Debug print
        cursor.execute(
            f"INSERT INTO {TABLE_NAME} (data) VALUES (%s)",
            (json.dumps(unified_data),)
        )
        db_conn.commit()
        print("Insert successful")  # Confirm insert
        return True
    except Exception as e:
        print(f"Insert error: {e}")  # Print any error
        traceback.print_exc()        # Print full stack trace
        db_conn.rollback()
        return False
    finally:
        cursor.close()
    """Inserts a unified data record into the database."""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        sql = '''
            INSERT INTO device_data (deviceID, deviceType, timestamp, country, city, area, factory, section, status, temperature)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        '''
        
        record = (
            data['deviceID'],
            data['deviceType'],
            data['timestamp'],
            data['location']['country'],
            data['location']['city'],
            data['location']['area'],
            data['location']['factory'],
            data['location']['section'],
            data['data']['status'],
            data['data']['temperature']
        )
        
        cursor.execute(sql, record)
        conn.commit()
        conn.close()
        logging.info(f"Successfully inserted data for device {data['deviceID']}.")
        return True
    except sqlite3.Error as e:
        logging.error(f"Database error in insert_data: {e}")
        return False
    except KeyError as e:
        logging.error(f"Missing key in data for insertion: {e}")
        return False
        return False
