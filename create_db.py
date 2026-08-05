import pymysql

def create_database():
    try:
        # Connect without selecting a database
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password='pinky@2005'
        )

        cursor = connection.cursor()
        cursor.execute("CREATE DATABASE IF NOT EXISTS campusatdesk")

        print("Database 'campusatdesk' created or already exists.")

        cursor.close()
        connection.close()

    except Exception as e:
        print(f"Error creating database: {e}")

if __name__ == '__main__':
    create_database()