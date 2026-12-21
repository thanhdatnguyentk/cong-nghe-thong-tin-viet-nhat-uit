import mysql.connector
import os

# Retrieve database credentials from environment variables
db_host = os.getenv("DB_HOST", "localhost")
db_user = os.getenv("DB_USER", "rin")
db_password = os.getenv("DB_PASSWORD", "dat13031977")

try:
    mydb = mysql.connector.connect(
        host=db_host,
        user=db_user,
        password=db_password
    )
    print("Connection successful:", mydb)
except mysql.connector.Error as err:
    print(f"Error: {err}")