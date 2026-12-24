import sqlite3


class DatabaseError(Exception):
    # one generic error so the other files never need to know about sqlite3
    pass


class Database:
    """
    The only class that talks to the database engine.

    If we ever move from SQLite to something else (MySQL, PostgreSQL...),
    this is the only class that has to change. Everything else just calls
    fetch_one / fetch_all / execute.
    (other engines may use %s instead of ? for the parameters)
    """

    def __init__(self, path):
        self._path = path

    def _connect(self):
        # connection to the .db file
        return sqlite3.connect(self._path)

    def fetch_one(self, query, params=()):
        # run a SELECT and return the first row (or None)
        con = None
        try:
            con = self._connect()
            cur = con.cursor()
            cur.execute(query, params)
            return cur.fetchone()
        except sqlite3.Error as err:
            raise DatabaseError(str(err))
        finally:
            if con is not None:
                con.close()  # always close, even after an error

    def fetch_all(self, query, params=()):
        # same as fetch_one but returns every row
        con = None
        try:
            con = self._connect()
            cur = con.cursor()
            cur.execute(query, params)
            return cur.fetchall()
        except sqlite3.Error as err:
            raise DatabaseError(str(err))
        finally:
            if con is not None:
                con.close()

    def execute(self, query, params=()):
        # INSERT / UPDATE / DELETE / CREATE: these need a commit
        con = None
        try:
            con = self._connect()
            cur = con.cursor()
            cur.execute(query, params)
            con.commit()
        except sqlite3.Error as err:
            if con is not None:
                con.rollback()
            raise DatabaseError(str(err))
        finally:
            if con is not None:
                con.close()
