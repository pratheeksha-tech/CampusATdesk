import pymysql

connection = pymysql.connect(
    host='localhost',
    user='root',
    password='pinky@2005'
)

cursor = connection.cursor()

cursor.execute("""
ALTER USER 'root'@'localhost'
IDENTIFIED WITH mysql_native_password
BY 'pinky@2005';
""")

cursor.execute("FLUSH PRIVILEGES;")

cursor.execute("CREATE DATABASE IF NOT EXISTS campusatdesk;")

connection.commit()

cursor.close()
connection.close()

print("Database setup complete!")