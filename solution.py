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
    df = df.copy()
    try:
        check_column_name(new_column)
        parsed_operations = parse_role_string(role)
    except InvalidColumnCharacterException as e:
        print(e.message)
        return pd.DataFrame([])

    current_sign = '+'

    for idx, clause in enumerate(parsed_operations):
        match clause[0]:
            case 'column':
                if clause[1] not in df.columns:
                    print(f"Specified column {clause[1]} not in DataFrame columns.")
                    return pd.DataFrame([])
                if idx+1 < len(parsed_operations) and parsed_operations[idx+1][1] == '*':
                    # there will be multiplication so dont add / substract just yet save to buffer
                    if not '_temp' in df.columns:
                        df['_temp'] = df[clause[1]] * (-1) if current_sign == '-' else df[clause[1]]
                        current_sign = '+' # flip back to default
                    else:
                        print('brr')
                        # temp is already there and next will be multiplication, dont add it yet just expand
                        df['_temp'] *= df[clause[1]]
                else:
                    # end, or there is a plus / minus
                    if '_temp' in df.columns:
                        if new_column not in df.columns:
                            df[new_column] = df['_temp'] * df[clause[1]]
                        else:
                            df[new_column] += df['_temp'] * df[clause[1]]
                        df.drop(['_temp'], axis=1, inplace=True)
                    else:
                        if new_column not in df.columns:
                            df[new_column] = df[clause[1]] * (-1) if current_sign == '-' else df[clause[1]]
                        else:
                            df[new_column] += df[clause[1]] * (-1) if current_sign == '-' else df[clause[1]]
                        current_sign = '+' # flip back to default
            case 'operator':
                if clause[1] in ['-', '+']:
                    current_sign = clause[1]
    return df
