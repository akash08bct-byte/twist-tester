import sqlite3
from pathlib import Path
from path import DB_PATH


def get_connection():
    conn = sqlite3.connect(
        str(DB_PATH),
        timeout=30,
        check_same_thread=False
    )

    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 30000")
    conn.execute("PRAGMA journal_mode = WAL")

    return conn


def create_tables():

    with get_connection() as conn:
        cursor = conn.cursor()

        # =================================
        # 1. TEST PARAMETERS TABLE
        # =================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS test_parameters (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                operator TEXT,
                department TEXT,
                machine_no TEXT,
                lot_no TEXT,
                no_of_tests INTEGER,
                count_type TEXT,
                nominal_count REAL,
                nominal_twist REAL,
                twist_unit TEXT,
                twist_constant REAL,
                twist_wheel REAL,
                elongation_mm REAL,
                specimen_length REAL,
                length_unit TEXT,
                direction TEXT,
                yarn_type TEXT,
                shift TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # =================================
        # 2. TEST READINGS TABLE
        # =================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS test_readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                parameter_id INTEGER,
                test_no INTEGER,
                machine_no TEXT,
                tpi REAL,
                tpm REAL,
                reading_mode TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (parameter_id)
                    REFERENCES test_parameters(id)
            )
        """)
        # =================================
        # 3. SHIFTS TABLE
        # =================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS shifts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                shift_name TEXT NOT NULL UNIQUE,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.commit()
        print("✅ Database tables created successfully.")

        
def check_duplicate_parameters(data):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id FROM test_parameters
            WHERE operator = ?
            AND department = ?
            AND machine_no = ?
            AND lot_no = ?
            AND no_of_tests = ?
            AND count_type = ?
            AND nominal_count = ?
            AND nominal_twist = ?
            AND twist_unit = ?
            AND twist_constant = ?
            AND twist_wheel = ?
            AND elongation_mm = ?
            AND specimen_length = ?
            AND length_unit = ?
            AND direction = ?
            AND yarn_type = ?
            AND shift = ?
        """, (
            data["operator"],
            data["department"],
            data["machine"],
            data["lot"],
            int(data["tests"]),
            data["countType"],
            float(data["nominalCount"]),
            float(data["nominalTwist"]),
            data["twistUnit"],
            float(data["twistConstant"]),
            float(data["twistWheel"]),
            float(data["elongation"]),
            float(data["length"]),
            data["lengthUnit"],
            data["direction"],
            data["yarnType"],
            data["shift"]
        ))

        result = cursor.fetchone()

        return result[0] if result else False

    except Exception as error:
        print("Duplicate check error:", error)
        return False

    finally:
        conn.close()
        
def save_test_parameters(data):
    conn = get_connection()

    try:
        # 1. Check duplicate
        existing_id = check_duplicate_parameters(data)

        if existing_id:
            print("Duplicate parameters found. Not saved.")
            return existing_id

        cursor = conn.cursor()

        # 2. Insert new data
        cursor.execute("""
            INSERT INTO test_parameters (
                operator, department, machine_no, lot_no,
                no_of_tests, count_type, nominal_count,
                nominal_twist, twist_unit, twist_constant,
                twist_wheel, elongation_mm, specimen_length,
                length_unit, direction, yarn_type, shift
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data["operator"], data["department"],
            data["machine"], data["lot"], int(data["tests"]),
            data["countType"], float(data["nominalCount"]),
            float(data["nominalTwist"]), data["twistUnit"],
            float(data["twistConstant"]), float(data["twistWheel"]),
            float(data["elongation"]), float(data["length"]),
            data["lengthUnit"], data["direction"],
            data["yarnType"], data["shift"]
        ))

        conn.commit()
        print("Test parameters saved successfully.")
        return cursor.lastrowid

    except Exception as error:
        print("Parameter save error:", error)
        conn.rollback()
        return -1

    finally:
        conn.close()
               
# if __name__ == "__main__":
#     create_tables()
#     print("Database tables ready")