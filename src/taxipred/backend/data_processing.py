import pandas as pd

from taxipred.utils.constants import TAXI_CSV_PATH, TAXI_CLEAN_CSV_PATH


def clean_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    # Make a safe copy to avoid SettingWithCopyWarning
    df = df.copy()

    # 1) Drop rows where the target is missing
    df = df.dropna(subset=["Trip_Price"]).copy()

    # 2) Fill numeric columns with median
    numeric_cols = [
        "Trip_Distance_km",
        "Trip_Duration_Minutes",
        "Passenger_Count",
        "Base_Fare",
        "Per_Km_Rate",
        "Per_Minute_Rate",
    ]
    for col in numeric_cols:
        df.loc[:, col] = df[col].fillna(df[col].median())

    # 3) Fill categorical columns with mode
    cat_cols = ["Time_of_Day", "Day_of_Week", "Traffic_Conditions", "Weather"]
    for col in cat_cols:
        df.loc[:, col] = df[col].fillna(df[col].mode()[0])

    return df


# IQR based outlier cleaning
def remove_outliers_iqr(df: pd.DataFrame, col: str) -> pd.DataFrame:
    Q1 = df[col].quantile(0.25)
    Q3 = df[col].quantile(0.75)
    IQR = Q3 - Q1
    lower = Q1 - 1.5 * IQR
    upper = Q3 + 1.5 * IQR
    return df[(df[col] >= lower) & (df[col] <= upper)]


def main():
    df = pd.read_csv(TAXI_CSV_PATH)
    # Handle missing values
    df2 = clean_missing_values(df)

    # Remove outliers using IQR
    for col in ["Trip_Price", "Trip_Distance_km", "Trip_Duration_Minutes"]:
        df2 = remove_outliers_iqr(df2, col)

    print("Before:", df.shape)
    print("After:", df2.shape)
    print("Missing after cleaning:\n", df2.isna().sum())
    print(df.columns.tolist())


if __name__ == "__main__":
    main()
