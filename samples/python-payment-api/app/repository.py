import sqlite3

DATABASE = ":memory:"


class PaymentRepository:

    def __init__(self):
        self.connection = sqlite3.connect(DATABASE, check_same_thread=False)

        self.connection.execute("""
            CREATE TABLE payments (
                id INTEGER PRIMARY KEY,
                customer TEXT,
                amount REAL
            )
        """)

        self.connection.execute("""
            INSERT INTO payments VALUES
            (1, 'Alice', 100),
            (2, 'Bob', 200),
            (3, 'Alice', 300)
        """)

        self.connection.commit()

    def get_payment(self, payment_id):
        query = f"""
            SELECT * FROM payments
            WHERE id = {payment_id}
        """

        return self.connection.execute(query).fetchone()

    def get_payment_ids(self):
        rows = self.connection.execute("SELECT id FROM payments").fetchall()

        return [row[0] for row in rows]

    def get_by_customer(self, customer):
        query = f"""
            SELECT * FROM payments
            WHERE customer = '{customer}'
        """

        return self.connection.execute(query).fetchall()
