import pandas as pd
from typing import List
from string import ascii_lowercase, ascii_uppercase

class InvalidColumnCharacterException(Exception):
    def __init__(self, character : str, message : str = "Only letters and '_' allowed, given: "):
        self.message = message + character
        super().__init__(self.message)


def check_column_name(column_name : str):
    allowed_column_chars = ascii_lowercase + ascii_uppercase + '_'
    for char in column_name:
        if char not in allowed_column_chars:
            raise InvalidColumnCharacterException(char)

def parse_role_string(role : str) -> List:
    result = []
    current = ""
    for idx, char in enumerate(role):
        if char in ['+', '-', '*']:
            column_name = current.strip(' ')
            check_column_name(column_name)
            if not result:
                result.append({'op_before' : None, 'column_name' : column_name})
            else:
                result[len(result)-1]['column_name'] = column_name
            result.append({'op_before' : char, 'column_name' : None})
            current = ""
        else:
            current += char
    column_name = current.strip()
    check_column_name(column_name)
    if result:
        result[len(result)-1]['column_name'] = column_name
    else:
        result.append({'op_before' : None, 'column_name' : column_name})
    return result

def add_virtual_column(df: pd.DataFrame, role: str, new_column: str) -> pd.DataFrame:
    try:
        check_column_name(new_column)
        parsed_operations = parse_role_string(role)
    except InvalidColumnCharacterException as e:
        print(e.message)
        return pd.DataFrame([])

    for idx, operation in enumerate(parsed_operations):
        if operation['column_name'] not in df.columns:
            print(f"Specified column {operation['column_name']} not in DataFrame columns.")
            return pd.DataFrame([])

        # the first column gets saved by the default
        if operation['op_before'] is None:
            df[new_column] = df[operation['column_name']]

        # is there a next operation and is this operation a multiplication?
        next_op_multiplication = idx+1 < len(parsed_operations) and parsed_operations[idx+1]['op_before'] == '*'
        if next_op_multiplication:
            if not '_temp' in df.columns:
                last_sign = operation['op_before']
                df['_temp'] = df[operation['column_name']]
                continue

        match operation['op_before']:
            case '+':
                df[new_column] += df[operation['column_name']]
            case '-':
                df[new_column] -= df[operation['column_name']]
            case '*':
                if not next_op_multiplication:
                    # it is last value in chain of multiplication, so check what was the initial sign before the chain
                    match last_sign:
                        case '+':
                            df[new_column] += df['_temp'] * df[operation['column_name']]
                        case '-':
                            df[new_column] -= df['_temp'] * df[operation['column_name']]
                    df.drop(['_temp'], axis=1, inplace=True)
                else:
                    # dont modify the column yet just update the temp buffer
                    df['_temp'] *= df[operation['column_name']]

    return df
