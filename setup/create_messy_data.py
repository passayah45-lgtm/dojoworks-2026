import pandas as pd
import os

# Messy DojoWorks client export simulation
data = {
    'client_name': [
        'TechCorp Japan', 'MegaRetail Brazil', 'EuroFinance AG',
        'SingaTrade Ltd', None, 'AusPower Co',
        'NordicBank', None, 'LatinoHub', 'GhanaGrow',
        'techcorp japan', 'EUROFINANCE AG', 'SingaTrade Ltd'
    ],
    'country': [
        'Japan', 'Brazil', 'Germany',
        'Singapore', 'Nigeria', 'Australia',
        'Sweden', 'South Korea', 'Mexico', 'Ghana',
        'JAPAN', 'germany', 'singapore'
    ],
    'revenue': [
        95000, 72000, 130000,
        88000, None, 61000,
        110000, 99000, None, 40000,
        95000, 130000, 88000
    ],
    'region': [
        'APAC', 'LATAM', 'EMEA',
        'APAC', 'Africa', 'APAC',
        'EMEA', 'APAC', 'LATAM', 'Africa',
        'APAC', 'EMEA', 'APAC'
    ],
    'account_manager': [
        'Alice Tan', 'Bruno Silva', 'Chloe Dupont',
        'David Kim', 'Felix Okafor', 'Grace Chen',
        'Isla Brown', 'Hiro Nakamura', 'Bruno Silva', 'James Osei',
        'alice tan', 'CHLOE DUPONT', 'david kim'
    ],
    'status': [
        'Active', 'Active', 'Active',
        'Active', 'Pending', 'Active',
        'Active', 'active', 'pending', 'Active',
        'ACTIVE', 'Active', 'Active'
    ]
}

df = pd.DataFrame(data)

# save as CSV in data folder
output_path = r"D:\DojoWorks\data\messy_clients.csv"
df.to_csv(output_path, index=False)

print("Messy data created successfully!")
print(f"Location: {output_path}")
print(f"Shape: {df.shape[0]} rows x {df.shape[1]} columns")