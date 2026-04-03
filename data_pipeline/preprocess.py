import pandas as pd


def load_and_clean(csv_path: str, max_rows: int = 50000) -> pd.DataFrame:
    print(f"📂 Loading CSV: {csv_path}")
    df = pd.read_csv(csv_path, nrows=max_rows)
    print(f"   Raw rows: {len(df)}")

    df.dropna(subset=['Latitude', 'Longitude', 'Date', 'Case Number'], inplace=True)
    df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
    df.dropna(subset=['Date'], inplace=True)

    df['year']  = df['Date'].dt.year
    df['month'] = df['Date'].dt.month
    df['hour']  = df['Date'].dt.hour

    df['Primary Type']         = df['Primary Type'].str.strip().str.upper()
    df['Description']          = df['Description'].str.strip()
    df['Location Description'] = df['Location Description'].fillna('').str.strip()
    df['District']             = df['District'].fillna('0').astype(str).str.strip()
    df['Arrest']               = df['Arrest'].astype(bool)

    df.drop_duplicates(subset=['Case Number'], inplace=True)
    print(f"   Clean rows: {len(df)}")
    return df


def tag_crime(row) -> list:
    tags = []
    h = row['hour']
    if h < 6 or h >= 22:
        tags.append('night')
    elif h < 12:
        tags.append('morning')
    elif h < 18:
        tags.append('afternoon')
    else:
        tags.append('evening')

    c = str(row['Primary Type']).upper()
    if 'THEFT' in c or 'ROBBERY' in c:
        tags.append('property-crime')
    if 'ASSAULT' in c or 'BATTERY' in c:
        tags.append('violent-crime')
    if 'NARCOTICS' in c or 'DRUG' in c:
        tags.append('drug-related')
    return tags