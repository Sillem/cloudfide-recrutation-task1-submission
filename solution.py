import pandas as pd
from typing import List
from string import ascii_lowercase, ascii_uppercase

class InvalidColumnCharacterException(Exception):
    """Exception raised when disallowed character (not +, *, letters, _) encountered in the role or new column name
    """
    def __init__(self, character : str, message : str = "Only letters and '_' allowed, given: "):
        self.message = message + character
        super().__init__(self.message)

def check_column_name(column_name : str):
    """Void function for checking column name for illegal characters

    Parameters:
    column_name (str): Column name for validation

    Returns:
    None
    """
    allowed_column_chars = ascii_lowercase + ascii_uppercase + '_'
    for char in column_name:
        if char not in allowed_column_chars:
            raise InvalidColumnCharacterException(char)

def parse_role_string(role : str) -> List[tuple]:
    """Function that parses role into actionable list of operators (*,+,-) and column names

    Parameters:
    role (str): Expression that uses column_names and operators that requires parsing eg. "label_one + label_two"

    Returns:
    List[Tuple]: List of alternating tuples containing either column
        name or operator (marked by the [0] position) and value on the [1] position.
        Eg. [('column_name', 'label_one'), ('operator', '+'), ('column_name', 'label_two')]
    """
    result = []
    current_column_name = ""
    allowed_column_chars = ascii_lowercase + ascii_uppercase + '_'
    role = role.strip(' ') # removing trailing whitespaces
    for idx, char in enumerate(role):
        if char == ' ':
            continue
        elif char in allowed_column_chars:
            current_column_name += char
        elif char in ['+', '-', '*']:
            if current_column_name:
                result.append(("column", current_column_name))
                current_column_name = ""
            result.append(("operator", char))
        else:
            raise InvalidColumnCharacterException(char)
    result.append(("column", current_column_name))
    return result

def add_virtual_column(df: pd.DataFrame, role: str, new_column: str) -> pd.DataFrame:
    """Function that processes the pd.DataFrame (df) and according to expression (role) adds new column with specified name (new_column).

    Arguments:
    df (pd.DataFrame): DataFrame that will have new column added
    role (str): Expression according to which the new column will be calculated
    new_column (str): Name of the new column

    Returns:
    pd.DataFrame: modified DataFrame with added additional column
    """
    df = df.copy()
    try:
        check_column_name(new_column)
        parsed_operations = parse_role_string(role)
    except InvalidColumnCharacterException as e:
        print(e.message)
        return pd.DataFrame([])

    # holds last encountered sign to implement adding / substraction of multiplication results
    current_sign = '+'
    # variable for holding result of multiplication operations to maintain order of operations
    _temp = None
    df[new_column] = 0
    for idx, clause in enumerate(parsed_operations):
        match clause[0]:
            case 'column':
                if clause[1] not in df.columns:
                    print(f"Specified column {clause[1]} not in DataFrame columns.")
                    return pd.DataFrame([])
                if idx+1 < len(parsed_operations) and parsed_operations[idx+1][1] == '*':
                    # there will be multiplication so dont add / substract just yet save to buffer
                    if _temp is None:
                        _temp = df[clause[1]] * (-1) if current_sign == '-' else df[clause[1]].copy()
                        current_sign = '+' # flip back to default
                    else:
                        # temp is already there and next will be multiplication, dont add it yet just expand
                        _temp *= df[clause[1]]
                else:
                    # end of operations chain, or there is a plus / minus so need to commit possible multiplication result
                    if _temp is not None:
                        df[new_column] += _temp * df[clause[1]]
                        _temp = None
                    else:
                        df[new_column] += df[clause[1]] * (-1) if current_sign == '-' else df[clause[1]]
                        current_sign = '+' # flip back to default
            case 'operator':
                if clause[1] in ['-', '+']:
                    current_sign = clause[1]
    return df
