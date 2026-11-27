
from database import connect_db


# ADD INCOME
def add_income(amount, source, date):

    con = connect_db()
    cur = con.cursor()

    cur.execute("""
    INSERT INTO income (amount, source, date)
    VALUES (?, ?, ?)
    """, (amount, source, date))

    con.commit()
    con.close()


# GET ALL INCOME
def get_income():

    con = connect_db()
    cur = con.cursor()

    cur.execute("""
    SELECT * FROM income
    ORDER BY date DESC, id DESC
    """)

    records = cur.fetchall()

    con.close()

    return records


# UPDATE INCOME
def update_income(income_id, amount, source, date):

    con = connect_db()
    cur = con.cursor()

    cur.execute("""
    UPDATE income
    SET amount = ?, source = ?, date = ?
    WHERE id = ?
    """, (amount, source, date, income_id))

    con.commit()
    con.close()


# DELETE INCOME
def delete_income(income_id):

    con = connect_db()
    cur = con.cursor()

    cur.execute("""
    DELETE FROM income
    WHERE id = ?
    """, (income_id,))

    con.commit()
    con.close()
