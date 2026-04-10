import os
import sqlite3
import sys


def main():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(current_dir))),
        "training_data/data/training.db"
    )
    
    if not os.path.exists(db_path):
        print(f"Error: Database not found at {db_path}")
        sys.exit(1)
        
    print(f"Connecting to {db_path}...")
    conn = sqlite3.connect(db_path)
    
    try:
        print("Updating ID 3 to 'Work Capacity'...")
        conn.execute(
            "UPDATE training_types SET name = ?, rest_between_rounds_seconds = ? WHERE id = ?",
            ("Work Capacity", 90, 3)
        )
        
        cursor = conn.execute("SELECT id FROM training_types WHERE id = 5 or name = 'Strength Endurance'")
        if not cursor.fetchone():
            print("Inserting ID 5 for 'Strength Endurance'...")
            conn.execute(
                "INSERT INTO training_types (id, name, rest_between_rounds_seconds) VALUES (?, ?, ?)",
                (5, "Strength Endurance", 90)
            )
        else:
            print("ID 5 or 'Strength Endurance' already exists. Skipping insert.")
            
        print("\nVerification:")
        cursor = conn.execute("SELECT id, name FROM training_types ORDER BY id")
        for row in cursor.fetchall():
            print(f"- {row[0]}: {row[1]}")
            
        conn.commit()
        print("\nChanges committed successfully.")
        
    except Exception as e:
        conn.rollback()
        print(f"Error occurred: {e}")
        sys.exit(1)
    finally:
        conn.close()

if __name__ == "__main__":
    main()
