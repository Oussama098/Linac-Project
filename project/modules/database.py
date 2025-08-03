# modules/database.py (Corrected get_photos_for_step)

import sqlite3
import datetime
import os
from config import DATABASE_NAME

class DatabaseManager:
    def __init__(self, db_name=DATABASE_NAME):
        db_dir = os.path.dirname(db_name)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir)

        self.conn = sqlite3.connect(db_name, check_same_thread=False)
        self.cursor = self.conn.cursor()
        self._create_tables()

    def _create_tables(self):
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS installations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_title TEXT NOT NULL UNIQUE,
                date_started TEXT,
                status TEXT DEFAULT 'In Progress'
            )
        ''')
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS steps (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                installation_id INTEGER,
                step_description TEXT NOT NULL,
                is_completed INTEGER DEFAULT 0, -- 0 for False, 1 for True
                technician_comments TEXT,
                timestamp TEXT,
                FOREIGN KEY (installation_id) REFERENCES installations(id)
            )
        ''')
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS photos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                step_id INTEGER,
                installation_id INTEGER,
                photo_path TEXT,
                timestamp TEXT,
                FOREIGN KEY (step_id) REFERENCES steps(id),
                FOREIGN KEY (installation_id) REFERENCES installations(id)
            )
        ''')
        self.conn.commit()

    # --- Installation Management ---
    def get_all_installations(self):
        return self.cursor.execute("SELECT id, project_title, date_started, status FROM installations").fetchall()

    def delete_installation(self, installation_id):
        self.cursor.execute("DELETE FROM photos WHERE installation_id = ?", (installation_id,))
        self.cursor.execute("DELETE FROM steps WHERE installation_id = ?", (installation_id,))
        self.cursor.execute("DELETE FROM installations WHERE id = ?", (installation_id,))
        self.conn.commit()
        return True

    def get_installation_by_id(self, install_id):
        return self.cursor.execute("SELECT id, project_title, date_started, status FROM installations WHERE id = ?", (install_id,)).fetchone()

    def add_installation(self, project_title):
        try:
            self.cursor.execute("INSERT INTO installations (project_title, date_started, status) VALUES (?, ?, ?)",
                                (project_title, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "In Progress"))
            self.conn.commit()
            return self.cursor.lastrowid
        except sqlite3.IntegrityError:
            return None

    def update_installation_status(self, install_id, status):
        self.cursor.execute("UPDATE installations SET status = ? WHERE id = ?", (status, install_id))
        self.conn.commit()

    # --- Step Management ---
    def get_step_by_desc(self, installation_id, step_description):
        return self.cursor.execute("SELECT id, is_completed, technician_comments FROM steps WHERE installation_id = ? AND step_description = ?",
                                   (installation_id, step_description)).fetchone()

    def add_step(self, installation_id, step_description):
        self.cursor.execute("INSERT INTO steps (installation_id, step_description) VALUES (?, ?)",
                            (installation_id, step_description))
        self.conn.commit()
        return self.cursor.lastrowid

    def update_step(self, step_id, is_completed, comments):
        self.cursor.execute("UPDATE steps SET is_completed = ?, technician_comments = ?, timestamp = ? WHERE id = ?",
                            (int(is_completed), comments, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), step_id))
        self.conn.commit()

    def get_steps_for_installation(self, installation_id):
        return self.cursor.execute("SELECT step_description, is_completed, technician_comments, timestamp FROM steps WHERE installation_id = ?",
                                   (installation_id,)).fetchall()

    # --- Photo Management ---
    def add_photo(self, step_id, installation_id, photo_path):
        self.cursor.execute("INSERT INTO photos (step_id, installation_id, photo_path, timestamp) VALUES (?, ?, ?, ?)",
                            (step_id, installation_id, photo_path, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        self.conn.commit()
        return self.cursor.lastrowid # Ensure this returns the ID

    def get_photos_for_step(self, step_id):
        # THIS IS THE CRUCIAL CORRECTION: Select both 'id' and 'photo_path'
        self.cursor.execute("SELECT id, photo_path FROM photos WHERE step_id = ?", (step_id,))
        return self.cursor.fetchall()

    def delete_photo(self, photo_id):
        self.cursor.execute("SELECT photo_path FROM photos WHERE id = ?", (photo_id,))
        result = self.cursor.fetchone()
        if result:
            photo_path = result[0]

            print(f"DEBUG: Attempting to delete photo_id: {photo_id}")
            print(f"DEBUG: Photo path from DB: {photo_path}")

            # Normalize the path to ensure consistency
            normalized_photo_path = os.path.normpath(photo_path)
            print(f"DEBUG: Normalized photo path: {normalized_photo_path}")

            if os.path.exists(normalized_photo_path):
                print(f"DEBUG: File EXISTS at: {normalized_photo_path}")
                try:
                    os.remove(normalized_photo_path)
                    print(f"DEBUG: Successfully DELETED file: {normalized_photo_path}")
                except OSError as e:
                    print(f"ERROR: Could not delete file {normalized_photo_path}: {e}")
                    # You might want to return False here if the file deletion failed
                    # return False
            else:
                print(f"DEBUG: File does NOT EXIST at: {normalized_photo_path}")
                # This could mean the file was already manually deleted, or the path is wrong.
                # We'll still delete the DB entry in this case.

            # Delete the record from the database
            self.cursor.execute("DELETE FROM photos WHERE id = ?", (photo_id,))
            self.conn.commit()
            print(f"DEBUG: Deleted DB entry for photo_id: {photo_id}")
            return True
        print(f"DEBUG: Photo with ID {photo_id} not found in database.")
        return False

    def close(self):
        self.conn.close()