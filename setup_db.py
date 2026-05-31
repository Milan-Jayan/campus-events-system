import mysql.connector

def setup_database():
    print("Connecting to MySQL...")
    try:
        # Most local setups (like XAMPP) use user 'root' and empty password
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="root" 
        )
        cursor = conn.cursor()
        
        print("Creating Database 'campus_events_db'...")
        cursor.execute("CREATE DATABASE IF NOT EXISTS campus_events_db")
        cursor.execute("USE campus_events_db")
        
        print("Creating Tables...")
        
        # 1. Clubs
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS Clubs (
            club_id INT AUTO_INCREMENT PRIMARY KEY,
            club_name VARCHAR(100) NOT NULL
        )
        """)
        
        # 2. Venues
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS Venues (
            venue_id INT AUTO_INCREMENT PRIMARY KEY,
            venue_name VARCHAR(100) NOT NULL,
            capacity INT NOT NULL
        )
        """)
        
        # 3. Students
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS Students (
            student_id VARCHAR(20) PRIMARY KEY,
            first_name VARCHAR(50) NOT NULL,
            last_name VARCHAR(50) NOT NULL,
            email VARCHAR(100)
        )
        """)
        
        # 4. Events
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS Events (
            event_id INT AUTO_INCREMENT PRIMARY KEY,
            event_name VARCHAR(100) NOT NULL,
            club_id INT,
            venue_id INT,
            event_date DATE,
            FOREIGN KEY (club_id) REFERENCES Clubs(club_id),
            FOREIGN KEY (venue_id) REFERENCES Venues(venue_id)
        )
        """)
        
        # 5. Tickets (Junction Table)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS Tickets (
            ticket_id INT AUTO_INCREMENT PRIMARY KEY,
            student_id VARCHAR(20),
            event_id INT,
            booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES Students(student_id),
            FOREIGN KEY (event_id) REFERENCES Events(event_id),
            UNIQUE KEY unique_booking (student_id, event_id)
        )
        """)
        
        print("Inserting Sample Data...")
        
        # Clear existing data to avoid duplicates
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        cursor.execute("TRUNCATE TABLE Tickets")
        cursor.execute("TRUNCATE TABLE Events")
        cursor.execute("TRUNCATE TABLE Students")
        cursor.execute("TRUNCATE TABLE Venues")
        cursor.execute("TRUNCATE TABLE Clubs")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
        
        # Insert Data
        cursor.execute("INSERT INTO Clubs (club_name) VALUES ('Computer Science Club'), ('Music Society'), ('Debate Club'), ('Art Society')")
        cursor.execute("INSERT INTO Venues (venue_name, capacity) VALUES ('Main Auditorium', 500), ('Open Air Theatre', 1000), ('Lecture Hall A', 50), ('Mini Hall', 2)")
        cursor.execute("INSERT INTO Students (student_id, first_name, last_name, email) VALUES ('25MCAR0285', 'Milan', 'Jayan', 'milan@college.edu'), ('24BCS012', 'Alice', 'Smith', 'alice@college.edu')")
        cursor.execute("INSERT INTO Events (event_name, club_id, venue_id, event_date) VALUES ('Tech Hackathon', 1, 1, '2026-06-15'), ('Spring Concert', 2, 2, '2026-06-20'), ('Debate Championship', 3, 4, '2026-07-01')")
        cursor.execute("INSERT INTO Tickets (student_id, event_id) VALUES ('25MCAR0285', 1), ('24BCS012', 1), ('25MCAR0285', 2)")
        
        conn.commit()
        print("[SUCCESS] MySQL Database and Sample Data Created Successfully!")
        
    except Exception as e:
        print("[ERROR]", e)
        print("IMPORTANT: Please check your MySQL password in the script above (line 8)!")

if __name__ == "__main__":
    setup_database()
