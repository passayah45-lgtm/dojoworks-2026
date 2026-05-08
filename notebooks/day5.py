import pandas as pd

# load the messy data
df = pd.read_csv(r"D:\DojoWorks\data\messy_clients.csv")

# Step 1: first look at the messy data
print("RAW MESSY DATA:")
print("-" * 60)
print(df)

print("\nShape:", df.shape)
print("\nMissing values per column:")
print("-" * 60)
print(df.isnull().sum())

print("\nData types:")
print("-" * 60)
print(df.dtypes)
# Step 2: remove duplicate rows
print("\nBEFORE removing duplicates:", df.shape[0], "rows")
df = df.drop_duplicates(subset=['client_name', 'country', 'revenue'])
print("AFTER removing duplicates:", df.shape[0], "rows")

# Step 3: fix inconsistent text: capitalize client_name
df['client_name'] = df['client_name'].str.title()

# Step 4: fix inconsistent text: capitalize country
df['country'] = df['country'].str.title()

# Step 5: fix inconsistent text: capitalize account_manager
df['account_manager'] = df['account_manager'].str.title()

# Step 6: fix status column: make all values consistent
df['status'] = df['status'].str.capitalize()

print("\nAFTER fixing text consistency:")
print("-" * 60)
print(df[['client_name', 'country', 'account_manager', 'status']])

# Step 7: handle missing client_name
print("\nRows with missing client_name:")
print("-" * 60)
print(df[df['client_name'].isnull()])

# drop rows where client_name is missing  can't have a client without a name
df = df.dropna(subset=['client_name'])
print("\nAFTER dropping missing client names:", df.shape[0], "rows")

# Step 8: handle missing revenue
print("\nRows with missing revenue:")
print("-" * 60)
print(df[df['revenue'].isnull()])

# fill missing revenue with regional median
df['revenue'] = df.groupby('region')['revenue'].transform(
    lambda x: x.fillna(x.median())
)
print("\nAFTER filling missing revenue with regional median:")
print("-" * 60)
print(df[['client_name', 'region', 'revenue']])

# Step 9: rename columns to be more professional
df = df.rename(columns={
    'client_name'     : 'Client',
    'country'         : 'Country',
    'revenue'         : 'Revenue',
    'region'          : 'Region',
    'account_manager' : 'Account Manager',
    'status'          : 'Status'
})

# Step 10: format revenue as integer
df['Revenue'] = df['Revenue'].astype(int)

# Step 11: reset index after all cleaning
df = df.reset_index(drop=True)

print("\nFINAL CLEAN DATA:")
print("-" * 60)
print(df)

print("\nFinal shape:", df.shape)
print("\nAny missing values left?")
print(df.isnull().sum())

# Step 12: save clean data to outputs folder
output_path = r"D:\DojoWorks\outputs\clean_clients.csv"
df.to_csv(output_path, index=False)
print(f"\nClean data saved to: {output_path}")