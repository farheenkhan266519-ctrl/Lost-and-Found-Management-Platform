"""All communication with SQL Server goes through this file.

Values are always passed as parameters (the ? signs), never joined into
the SQL text. This protects the app from SQL injection.
"""
import re

import pyodbc
from flask import g

import config


class DatabaseUnavailable(Exception):
    """SQL Server could not be reached."""


class RuleError(Exception):
    """A stored procedure rejected the action; the text is safe to show."""


def _connection_string():
    drivers = [d for d in pyodbc.drivers() if re.fullmatch(r"ODBC Driver \d+ for SQL Server", d)]
    if not drivers:
        raise DatabaseUnavailable("Microsoft ODBC Driver for SQL Server is not installed.")
    newest = max(drivers, key=lambda d: int(re.search(r"\d+", d).group()))
    parts = [
        f"DRIVER={{{newest}}}",
        f"SERVER={config.DB_SERVER}",
        f"DATABASE={config.DB_NAME}",
        "TrustServerCertificate=yes",  # needed for a local SQL Server
    ]
    if config.DB_USER:
        parts += [f"UID={config.DB_USER}", f"PWD={{{config.DB_PASSWORD.replace('}', '}}')}}}"]
    else:
        parts.append("Trusted_Connection=yes")
    return ";".join(parts)


def get_db():
    """Open one connection per web request."""
    if "db" not in g:
        try:
            # autocommit: the stored procedures manage their own transactions
            g.db = pyodbc.connect(_connection_string(), autocommit=True, timeout=5)
        except pyodbc.Error as error:
            raise DatabaseUnavailable(str(error)) from error
    return g.db


def close_db(_error=None):
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


def query(sql, *params):
    """Run a SELECT and return a list of dictionaries."""
    cursor = get_db().cursor()
    cursor.execute(sql, params)
    columns = [column[0] for column in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def query_one(sql, *params):
    rows = query(sql, *params)
    return rows[0] if rows else None


def execute(sql, *params):
    """Run INSERT, UPDATE or DELETE and return the number of changed rows."""
    cursor = get_db().cursor()
    cursor.execute(sql, params)
    return cursor.rowcount


def call(procedure, **params):
    """Run a stored procedure. Returns its first result row, if it has one."""
    arguments = ", ".join(f"@{name}=?" for name in params)
    cursor = get_db().cursor()
    try:
        cursor.execute(f"EXEC dbo.{procedure} {arguments}", tuple(params.values()))
    except pyodbc.Error as error:
        # Our own THROW errors use numbers 50001 to 50098
        match = re.search(r"\[SQL Server\](.*?) \((500\d\d)\)", str(error))
        if match:
            raise RuleError(match.group(1)) from error
        raise
    if cursor.description is None:
        return None
    row = cursor.fetchone()
    return dict(zip([c[0] for c in cursor.description], row)) if row else None
