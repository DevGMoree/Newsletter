import sqlite3

class DB:
    def __init__(self, db_file):
        self.connection = sqlite3.connect(db_file)
        self.cursor = self.connection.cursor()

    def check_history(self, id):
        with self.connection:
            return self.connection.execute("SELECT * FROM history WHERE id = ?", (id,)).fetchone()

    def check_history_of_text(self, text):
        with self.connection:
            return self.connection.execute("SELECT * FROM history WHERE text = ?", (text,)).fetchone()

    def add_history(self, text):
        with self.connection:
            if not self.check_history_of_text(text=text):
                return self.connection.execute("INSERT INTO history (text) VALUES (?)", (text,))
            return None
    
    def delete_history(self, id):
        with self.connection:
            return self.connection.execute("DELETE FROM history WHERE id = ?", (id,))
    
    def check_all_history(self):
        with self.connection:
            return self.connection.execute("SELECT * FROM history").fetchall()