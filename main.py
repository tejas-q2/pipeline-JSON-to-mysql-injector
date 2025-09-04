import os
import shutil
import time
import json
import logging
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import mysql.connector  # <-- Added

import config
import data_transformer
import database_handler  # fixed typo

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

class DataFileHandler(FileSystemEventHandler):
    def __init__(self, db_conn):
        super().__init__()
        self.db_conn = db_conn

    def on_created(self, event):
        print(f"on_created triggered for: {event.src_path}")  # Debug
        if not event.is_directory:
            time.sleep(1)
            self.process_file(event.src_path)

    def process_file(self, filepath):
        filename = os.path.basename(filepath)
        logging.info(f"New file detected: {filename}")

        try:
            print(f"Opening file: {filepath}")  # Debug
            with open(filepath, 'r') as f:
                raw_data = json.load(f)
            print(f"Raw data loaded: {raw_data}")  # Debug

            unified_data = data_transformer.transform_data(raw_data)
            print(f"Unified data: {unified_data}")  # Debug
            logging.info(f"Successfully transformed data from {filename}.")

            print("Inserting:", json.dumps(unified_data))  # Debug print

            result = database_handler.insert_data(self.db_conn, unified_data)
            print(f"Insert result: {result}")  # Debug

            if result:
                shutil.move(filepath, os.path.join(config.PROCESSED_DIR, filename))
                logging.info(f"Moved {filename} to '{config.PROCESSED_DIR}'.")
            else:
                raise Exception("Failed to insert data into the database.")

        except (json.JSONDecodeError, ValueError, KeyError) as e:
            logging.error(f"Error processing {filename}: {e}. Moving to '{config.ERROR_DIR}'.")
            print(f"Error processing {filename}: {e}")  # Debug
            shutil.move(filepath, os.path.join(config.ERROR_DIR, filename))
        except Exception as e:
            logging.error(f"A critical error occurred with {filename}: {e}.")
            print(f"A critical error occurred with {filename}: {e}")  # Debug
            if os.path.exists(filepath):
                shutil.move(filepath, os.path.join(config.ERROR_DIR, filename))

def setup_directories():
    """Create necessary directories if they don't exist."""
    os.makedirs(config.INPUT_DIR, exist_ok=True)
    os.makedirs(config.PROCESSED_DIR, exist_ok=True)
    os.makedirs(config.ERROR_DIR, exist_ok=True)
    logging.info("Input, Processed, and Error directories are ready.")

if __name__ == "__main__":
    setup_directories()
    db_conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="tejas2027",
        database="college"
    )
    database_handler.create_database(db_conn)  # pass db_conn

    event_handler = DataFileHandler(db_conn)  # pass db_conn
    observer = Observer()
    observer.schedule(event_handler, config.INPUT_DIR, recursive=False)

    observer.start()
    logging.info(f"🚀 Monitoring started on folder: '{config.INPUT_DIR}'")
    logging.info("Press Ctrl+C to stop the pipeline.")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        logging.info("Monitoring stopped by user.")
    finally:
        db_conn.close()  # <-- Close MySQL connection

    observer.join()

    print("Program exited. If you did not see any debug output above,")
    print("make sure you placed a JSON file in the input folder *while the program was running*.")
    print("If you placed the file before running, move it out and back in, or add a new file.")
