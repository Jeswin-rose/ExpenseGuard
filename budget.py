
from database import connect_db


# ADD OR UPDATE BUDGET
def add_budget(category, amount, month):

    con = connect_db()
    cur = con.cursor()

    # Check whether a budget already exists
    cur.execute("""
    SELECT id FROM budget
    WHERE category = ? AND month = ?
    """, (category, month))

    existing = cur.fetchone()

    if existing:

        cur.execute("""
        UPDATE budget
        SET amount = ?
        WHERE id = ?
        """, (amount, existing[0]))

    else:

        cur.execute("""
        INSERT INTO budget (category, amount, month)
        VALUES (?, ?, ?)
        """, (category, amount, month))

    con.commit()
    con.close()


# GET ALL BUDGETS
def get_budgets():

    con = connect_db()
    cur = con.cursor()

    cur.execute("""
    SELECT * FROM budget
    ORDER BY month DESC, category
    """)

    records = cur.fetchall()

    con.close()

    return records


# DELETE BUDGET
def delete_budget(budget_id):

    con = connect_db()
    cur = con.cursor()

    cur.execute("""
    DELETE FROM budget WHERE id = ?
    """, (budget_id,))

    con.commit()
    con.close()
