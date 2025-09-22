import sqlite3

class DB:
    def __init__(self, db_file):
        self.connection = sqlite3.connect(db_file)
        self.cursor = self.connection.cursor()

    def check_all_users(self):
        with self.connection:
            return self.connection.execute("SELECT * FROM users").fetchall()
    
    def add_user(self, api_id, api_hash, number):
        with self.connection:
            return self.connection.execute("INSERT INTO users (api_id, api_hash, number) VALUES (?, ?, ?)", (api_id, api_hash, number,))
    
    def check_user(self, _id):
        with self.connection:
            return self.connection.execute("SELECT * FROM users WHERE id = ?", (_id,)).fetchone()