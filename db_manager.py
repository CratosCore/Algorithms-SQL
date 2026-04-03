import sqlite3
import logging
DB_Name = "tours.db"
def init_db(db_path=DB_Name):
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tours (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                group_name TEXT NOT NULL,
                subject TEXT NOT NULL,
                grade INTEGER,
                exam_date TEXT,
                status TEXT
            )
        """)

    logging.info("Таблица tours успешно создана или уже существует")

def insert_many_tours(data: list[dict]):
    right_rows = 0
    try:
        with sqlite3.connect(DB_Name) as conn:
            cursor = conn.cursor()
            valid_rows = [
                (
                    row["Student ID"],
                    row["Name"],
                    row["Group"],
                    row["Subject"],
                    row["Grade"],
                    row["ExamDate"],
                    row["Status"],
                )
                for row in data
            ]

            cursor.executemany("""
                INSERT INTO tours 
                (student_id, name, group_name, subject, grade, exam_date, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, valid_rows)

            right_rows = cursor.rowcount
            logging.info(f"Успешно вставлено {right_rows} записей")

    except sqlite3.IntegrityError as e:
        logging.error(f"Ошибка целостности: {e}")
    except sqlite3.OperationalError as e:
        logging.error(f"Ошибка SQLite: {e}")
    return right_rows

def get_all_tours():
    try:
        with sqlite3.connect(DB_Name) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM tours ORDER BY id")
            rows = cursor.fetchall()
            columns = [col[0] for col in cursor.description]
            result = []
            for row in rows:
                result.append(dict(zip(columns, row)))
            return result
    except Exception as e:
        logging.error(f"Ошибка получения данных: {e}")
        return []

def get_analysis_results():
    try:
        with sqlite3.connect(DB_Name) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM tours WHERE status='Сдал'")
            passed = cursor.fetchone()[0]
            cursor.execute("""
                SELECT subject, AVG(grade)
                FROM tours
                GROUP BY subject
            """)
            averages = cursor.fetchall()

            cursor.execute("SELECT name FROM tours WHERE status='Не сдал'")
            failed = [row[0] for row in cursor.fetchall()]
            return {
                "passed": passed,
                "averages": averages,
                "failed": failed
            }
    except Exception as e:
        logging.error(f"Ошибка анализа: {e}")
        return []

def clear_table():
    try:
        with sqlite3.connect(DB_Name) as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM tours")
            logging.info("Таблица очищена")
    except Exception as e:
        logging.error(f"Ошибка очистки таблицы: {e}")