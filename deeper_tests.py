import pandas as pd
from solution import add_virtual_column
#### ADDED TESTS
def test_multiplication_order():
    df = pd.DataFrame([[1, 2]] * 2, columns = ["label_one", "label_two"])
    df_expected = pd.DataFrame([[1, 2, 8]] * 2, columns = ["label_one", "label_two", "label_three"])
    df_result = add_virtual_column(df, "label_one + label_two * label_two * label_two - label_one ", "label_three")
    assert df_result.equals(df_expected), f"Order of multiplication shall be maintained. \n\nResult:\n\n{df_result}\n\nExpected:\n\n{df_expected}"

def test_negative_first():
    df = pd.DataFrame([[1]] * 2, columns = ["label_one"])
    df_expected = pd.DataFrame([[1, -1]] * 2, columns = ["label_one", "label_two"])
    df_result = add_virtual_column(df, "-label_one", "label_two")
    assert df_result.equals(df_expected), f"Order of multiplication shall be maintained. \n\nResult:\n\n{df_result}\n\nExpected:\n\n{df_expected}"

def test_negative_first_and_then_addition():
    df = pd.DataFrame([[1, 2]] * 2, columns = ["label_one", "label_two"])
    df_expected = pd.DataFrame([[1, 2, 5]] * 2, columns = ["label_one", "label_two", "label_three"])
    df_result = add_virtual_column(df, "-label_one +label_two + label_two * label_two", "label_three")
    assert df_result.equals(df_expected), f"More complicated formulas should work as well. \n\nResult:\n\n{df_result}\n\nExpected:\n\n{df_expected}"
