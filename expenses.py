
from database import connect_db


# ADD EXPENSE
def add_expense(amount, category, date):

    con = connect_db()
    cur = con.cursor()

    cur.execute("""
    INSERT INTO expenses (amount, category, date)
    VALUES (?, ?, ?)
    """, (amount, category, date))

    con.commit()
    con.close()


# GET ALL EXPENSES
def get_expenses():

    con = connect_db()
    cur = con.cursor()

    cur.execute("""
    SELECT id, amount, category, date
    FROM expenses
    ORDER BY date DESC, id DESC
    """)

    records = cur.fetchall()

    con.close()

    return records


# UPDATE EXPENSE
def update_expense(expense_id, amount, category, date):

    con = connect_db()
    cur = con.cursor()

    cur.execute("""
    UPDATE expenses
    SET amount = ?, category = ?, date = ?
    WHERE id = ?
    """, (amount, category, date, expense_id))

    con.commit()
    con.close()


# DELETE EXPENSE
def delete_expense(expense_id):

    con = connect_db()
    cur = con.cursor()

    cur.execute("""
    DELETE FROM expenses
    WHERE id = ?
    """, (expense_id,))

    con.commit()
    con.close()
