import csv
import sys

# -------------------------------
# STEP 1: LOAD CSV FILE
# -------------------------------
def load_csv(filename):
    try:
        with open(filename, newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            return list(reader)
    except FileNotFoundError:
        raise Exception(f"File '{filename}' not found.")


# -------------------------------
# STEP 2: PARSE SQL QUERY
# -------------------------------
def parse_query(query):
    query = query.strip().rstrip(";")

    if not query.upper().startswith("SELECT"):
        raise Exception("Only SELECT queries are supported.")

    # Split SELECT and FROM
    try:
        select_part, rest = query.split("FROM", 1)
    except ValueError:
        raise Exception("Invalid SQL syntax. Missing FROM clause.")

    select_part = select_part.replace("SELECT", "").strip()
    rest = rest.strip()

    # Check WHERE
    if "WHERE" in rest.upper():
        from_part, where_part = rest.split("WHERE", 1)
        where_part = where_part.strip()
    else:
        from_part = rest
        where_part = None

    table_name = from_part.strip()

    # Handle COUNT
    is_count = False
    count_column = None
    select_columns = []

    if select_part.upper().startswith("COUNT"):
        is_count = True
        inside = select_part[6:-1].strip()
        count_column = inside
    elif select_part == "*":
        select_columns = ["*"]
    else:
        select_columns = [col.strip() for col in select_part.split(",")]

    # Parse WHERE clause
    where_clause = None
    if where_part:
        operators = ["<=", ">=", "!=", "=", "<", ">"]
        for op in operators:
            if op in where_part:
                col, val = where_part.split(op, 1)
                where_clause = {
                    "column": col.strip(),
                    "operator": op,
                    "value": val.strip().strip("'").strip('"')
                }
                break
        if where_clause is None:
            raise Exception("Invalid WHERE clause.")

    return {
        "select_columns": select_columns,
        "table": table_name,
        "where": where_clause,
        "is_count": is_count,
        "count_column": count_column
    }


# -------------------------------
# STEP 3: APPLY WHERE FILTER
# -------------------------------
def apply_where(rows, where):
    if not where:
        return rows

    col = where["column"]
    op = where["operator"]
    val = where["value"]

    filtered = []

    for row in rows:
        if col not in row:
            raise Exception(f"Column '{col}' does not exist.")

        row_val = row[col]

        # Try numeric comparison
        try:
            row_val = float(row_val)
            val = float(val)
        except ValueError:
            pass

        if (
            (op == "=" and row_val == val) or
            (op == "!=" and row_val != val) or
            (op == ">" and row_val > val) or
            (op == "<" and row_val < val) or
            (op == ">=" and row_val >= val) or
            (op == "<=" and row_val <= val)
        ):
            filtered.append(row)

    return filtered


# -------------------------------
# STEP 4: APPLY COUNT
# -------------------------------
def apply_count(rows, column):
    if column == "*":
        return len(rows)

    count = 0
    for row in rows:
        if column not in row:
            raise Exception(f"Column '{column}' does not exist.")
        if row[column] not in ("", None):
            count += 1
    return count


# -------------------------------
# STEP 5: APPLY SELECT
# -------------------------------
def apply_select(rows, columns):
    if columns == ["*"]:
        return rows

    result = []
    for row in rows:
        new_row = {}
        for col in columns:
            if col not in row:
                raise Exception(f"Column '{col}' does not exist.")
            new_row[col] = row[col]
        result.append(new_row)

    return result


# -------------------------------
# STEP 6: EXECUTE QUERY
# -------------------------------
def execute_query(parsed, data):
    filtered_rows = apply_where(data, parsed["where"])

    if parsed["is_count"]:
        return apply_count(filtered_rows, parsed["count_column"])

    return apply_select(filtered_rows, parsed["select_columns"])


# -------------------------------
# STEP 7: PRINT RESULTS
# -------------------------------
def print_results(results):
    if isinstance(results, int):
        print("\nCOUNT")
        print("-----")
        print(results)
        return

    if not results:
        print("\nNo results found.")
        return

    headers = results[0].keys()
    print("\n" + " | ".join(headers))
    print("-" * 40)

    for row in results:
        print(" | ".join(str(v) for v in row.values()))


# -------------------------------
# STEP 8: CLI (REPL)
# -------------------------------
def main():
    filename = input("Enter CSV filename: ")
    data = load_csv(filename)

    print("\nSQL Engine Ready (type 'exit' to quit)\n")

    while True:
        query = input("sql> ").strip()

        if query.lower() in ("exit", "quit"):
            sys.exit("Goodbye!")

        try:
            parsed = parse_query(query)
            result = execute_query(parsed, data)
            print_results(result)
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()
