#!/usr/bin/env python3
"""
RegIntel AI - Synthetic Data Generator for CIMB Bank Berhad (Malaysian Context)
Generates comprehensive compliance datasets: customers, KYC documents, transactions,
cases, audit logs, and evidence checklists.
"""

import pandas as pd
import numpy as np
from faker import Faker
from datetime import datetime, timedelta
import json
import os
import random

# Initialize Faker (using en_US as base, with custom Malaysian data generation)
fake = Faker('en_US')
Faker.seed(42)
np.random.seed(42)
random.seed(42)

# Output directory
OUTPUT_DIR = "/mnt/agents/output/regintel-ai-cimb/data"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# =============================================================================
# HELPERS
# =============================================================================

def save_datasets(df, name):
    """Save DataFrame to both CSV and JSON."""
    csv_path = os.path.join(OUTPUT_DIR, f"{name}.csv")
    json_path = os.path.join(OUTPUT_DIR, f"{name}.json")
    df.to_csv(csv_path, index=False)
    df.to_json(json_path, orient="records", indent=2, date_format="iso")
    return csv_path, json_path

def random_date(start, end):
    """Generate a random date between start and end."""
    # Ensure start <= end
    if start > end:
        start, end = end, start
    delta = end - start
    if delta.days < 0:
        return start
    return start + timedelta(days=random.randint(0, max(0, delta.days)))

def generate_malaysian_nric():
    """Generate a realistic Malaysian NRIC number (YYMMDD-SS-NNNN)."""
    year = random.randint(50, 99) if random.random() < 0.7 else random.randint(0, 30)
    month = random.randint(1, 12)
    day = random.randint(1, 28)
    birth_date = f"{year:02d}{month:02d}{day:02d}"
    state = random.choice(["00", "01", "02", "03", "04", "05", "06", "07", "08", "09", "10",
                           "11", "12", "13", "14", "15", "16", "17", "18", "19", "20",
                           "21", "22", "23", "24", "25", "26", "27", "28", "29", "30",
                           "31", "32", "33", "34", "35", "36", "37", "38", "39", "40",
                           "41", "42", "43", "44", "45", "46", "47", "48", "49", "50",
                           "51", "52", "53", "54", "55", "56", "57", "58", "59", "60",
                           "61", "62", "63", "64", "65", "66", "67", "68", "69", "70",
                           "71", "72", "73", "74", "75", "76", "77", "78", "79", "80",
                           "81", "82", "83", "84", "85", "86", "87", "88", "89", "90",
                           "91", "92", "93", "94", "95", "96", "97", "98", "99"])
    unique = f"{random.randint(0, 9999):04d}"
    return f"{birth_date}-{state}-{unique}"

def generate_passport_number():
    """Generate a passport number."""
    prefix = random.choice(["A", "B", "C", "D", "E", "H", "K", "M", "P", "R", "S", "T", "W"])
    digits = f"{random.randint(1000000, 9999999)}"
    return f"{prefix}{digits}"

# =============================================================================
# 1. CUSTOMERS (200 records)
# =============================================================================

def generate_customers(n=200):
    print(f"Generating {n} customers...")
    
    # Malaysian name pools by ethnicity
    malay_first = ["Ahmad", "Muhammad", "Mohd", "Nurul", "Siti", "Aisyah", "Fatimah", "Aminah",
                   "Zulkifli", "Abdul", "Hassan", "Ismail", "Ibrahim", "Yusof", "Rahman",
                   "Hafiz", "Faris", "Aiman", "Danial", "Amirul", "Syafiq", "Iman", "Alya",
                   "Putri", "Intan", "Mawar", "Melati", "Bunga", "Dayang", "Sarina",
                   "Khairul", "Firdaus", "Azman", "Badrul", "Fadhil", "Luqman", "Harith",
                   "Nabil", "Irfan", "Aqil", "Ridhwan", "Shafiq", "Taufik", "Wan", "Raja"]
    malay_last = ["Abdullah", "Ahmad", "Ismail", "Ibrahim", "Yusof", "Rahman", "Hassan",
                  "Othman", "Musa", "Saleh", "Talib", "Hamzah", "Mat", "Daud", "Jusoh",
                  "Ariffin", "Shafie", "Taib", "Osman", "Rashid", "Salleh", "Idris",
                  "Ali", "Bakar", " Said", "Hashim", "Hussein", "Rahim", "Samad"]
    
    chinese_first_m = ["Wei", "Jun", "Ming", "Hao", "Kai", "Jia", "Li", "Xin", "Zhi", "Chen",
                       "Xiao", "Da", "Lei", "Feng", "Yong", "Jian", "Guo", "Ping", "An", "Hui",
                       "Wai", "Keong", "Boon", "Seng", "Hong", "Chee", "Chin", "Siong", "Tong"]
    chinese_first_f = ["Mei", "Li", "Hui", "Ling", "Xiu", "Ying", "Fang", "Jing", "Wei", "Lan",
                       "Xin", "Yu", "Yi", "Qing", "Yan", "Lian", "Siew", "Moi", "Choo", "Hwa",
                       "Poh", "Leng", "Eng", "Kheng", "Gek", "Lay", "Mui", "Sim", "Neo"]
    chinese_last = ["Tan", "Lim", "Lee", "Ng", "Chong", "Wong", "Chang", "Chan", "Teo", "Goh",
                    "Ong", "Yeo", "Tay", "Low", "Toh", "Sim", "Yeoh", "Koh", "Chew", "Lai",
                    "Ho", "Lau", "Loh", "Phua", "Thia", "Heng", "Mok", "Kwek", "Wee"]
    
    indian_first_m = ["Rajesh", "Suresh", "Kumar", "Vijay", "Arun", "Ravi", "Prakash", "Deepak",
                      "Karthik", "Manoj", "Sanjay", "Vikram", "Ramesh", "Ganesh", "Anand",
                      "Dinesh", "Mahesh", "Naveen", "Sathish", "Venkatesh", "Ram", "Krishnan"]
    indian_first_f = ["Priya", "Lakshmi", "Saraswati", "Devi", "Kavitha", "Meera", "Anitha",
                      "Sumathi", "Rajeswari", "Vijaya", "Santhi", "Latha", "Shanti", "Uma",
                      "Indra", "Sita", "Gauri", "Mala", "Leela", "Savitri", "Padma", "Kamala"]
    indian_last = ["Subramaniam", "Raju", "Nair", "Menon", "Pillai", "Rao", "Krishnan",
                   "Velu", "Gopal", "Sharma", "Patel", "Reddy", "Iyer", "Kapoor", "Das",
                   "Bose", "Choudhury", "Malhotra", "Banerjee", "Ghosh", "Mukherjee"]
    
    occupations_retail = ["Teacher", "Clerk", "Sales Executive", "Accountant", "Engineer",
                          "Nurse", "Administrative Officer", "Customer Service Rep", "Technician",
                          "Driver", "Retail Assistant", "Office Manager", "IT Support",
                          "Marketing Executive", "HR Executive", "Operations Executive",
                          "Business Development Exec", "Procurement Officer", "Finance Analyst",
                          "Lab Technician", "Pharmacist", "Architect", "Designer",
                          "Writer", "Journalist", "Consultant", "Analyst", "Supervisor"]
    
    occupations_premium = ["Senior Manager", "Director", "VP", "Head of Department", "Chief Engineer",
                           "Senior Consultant", "Partner", "Legal Counsel", "Senior Director",
                           "Executive Director", "Managing Director", "CFO", "COO", "CTO",
                           "General Manager", "Regional Manager", "Investment Banker",
                           "Portfolio Manager", "Private Banker", "Surgeon", "Specialist Doctor"]
    
    occupations_sme = ["Business Owner", "Managing Director", "CEO", "Founder", "Proprietor",
                       "Director", "General Manager", "Partner", "Co-Founder", "Chairman"]
    
    occupations_corporate = ["CFO", "CEO", "COO", "CTO", "Treasurer", "Finance Director",
                             "Group CFO", "Regional CFO", "Head of Treasury", "Corporate Director",
                             "Board Member", "Managing Director", "Country Head", "Group Treasurer"]
    
    employers = ["Petronas", "Maybank", "CIMB Group", "Public Bank", "Tenaga Nasional",
                 "Telekom Malaysia", "Sime Darby", "Axiata", "Genting Group", "AirAsia",
                 "Hong Leong Bank", "RHB Bank", "AMMB Holdings", "Bursa Malaysia",
                 "Malaysia Airlines", "Sunway Group", "YTL Corporation", "IOI Group",
                 "Maxis Communications", "Digi Telecommunications", "Celcom",
                 "UEM Group", "SP Setia", "Gamuda Berhad", "WCT Holdings",
                 "MISC Berhad", "Dialog Group", "Sapura Energy", "Bumi Armada",
                 "Malayan Banking", "Alliance Bank", "Affin Bank", "Bank Islam",
                 "MBSB Bank", "Kuwait Finance House", "PT Bank Negara Indonesia",
                 "Shinhan Bank", "Standard Chartered Malaysia", "HSBC Malaysia",
                 "Citibank Malaysia", "OCBC Bank", "UOB Malaysia", "Bank of China Malaysia",
                 "Construction Sector", "Manufacturing Sector", "IT Services", "Consulting Firm",
                 "Healthcare Provider", "Education Institution", "Government Department",
                 "Self-Employed", "SME Manufacturing", "Trading Company", "Logistics Firm",
                 "Food & Beverage", "Retail Chain", "Property Development", "Pharmaceutical"]
    
    records = []
    customer_ids = [f"C-{i:03d}" for i in range(1, n + 1)]
    
    # Pre-define high-risk and flagged customers
    high_risk_ids = random.sample(customer_ids, int(n * 0.15))
    pep_ids = random.sample(customer_ids, int(n * 0.10))
    sanctions_ids = random.sample(customer_ids, int(n * 0.05))
    
    # Ensure C-104 is high-risk for demo purposes
    if "C-104" not in high_risk_ids:
        high_risk_ids.append("C-104")
    
    for i, cid in enumerate(customer_ids):
        # Determine segment
        seg_roll = random.random()
        if seg_roll < 0.60:
            segment = "Retail"
        elif seg_roll < 0.75:
            segment = "Premium"
        elif seg_roll < 0.90:
            segment = "SME"
        else:
            segment = "Corporate"
        
        # Determine risk rating
        if cid in high_risk_ids:
            risk_rating = random.choices(["High", "Medium", "Low"], weights=[80, 15, 5])[0]
        else:
            risk_rating = random.choices(["Low", "Medium", "High"], weights=[55, 35, 10])[0]
        
        # Ethnicity
        ethnicity = random.choices(["Malay", "Chinese", "Indian", "Other"], weights=[50, 25, 15, 10])[0]
        
        # Name generation
        gender = random.choice(["M", "F"])
        if ethnicity == "Malay":
            first = random.choice(malay_first)
            last = random.choice(malay_last)
            if gender == "M":
                full_name = f"{first} bin {last}"
            else:
                full_name = f"{first} binti {last}"
        elif ethnicity == "Chinese":
            if gender == "M":
                first = random.choice(chinese_first_m)
            else:
                first = random.choice(chinese_first_f)
            last = random.choice(chinese_last)
            full_name = f"{last} {first}"
        elif ethnicity == "Indian":
            if gender == "M":
                first = random.choice(indian_first_m)
                full_name = f"{first} a/l {random.choice(indian_last)}"
            else:
                first = random.choice(indian_first_f)
                full_name = f"{first} a/p {random.choice(indian_last)}"
        else:
            full_name = fake.name()
        
        # ID type and number
        if random.random() < 0.85:
            id_type = "NRIC"
            id_number = generate_malaysian_nric()
            nationality = "Malaysian"
        else:
            id_type = "Passport"
            id_number = generate_passport_number()
            nationality = random.choice(["Singaporean", "Indonesian", "Thai", "Indian",
                                         "Chinese", "British", "Australian", "American",
                                         "Filipino", "Vietnamese", "Bangladeshi", "Pakistani",
                                         "Sri Lankan", "Nepali", "Korean", "Japanese",
                                         "German", "French", "Dutch", "Emirati", "Saudi"])
        
        # Date of birth (age 21-70)
        dob = random_date(datetime(1950, 1, 1), datetime(2004, 12, 31))
        
        # Occupation based on segment
        if segment == "Retail":
            occupation = random.choice(occupations_retail)
        elif segment == "Premium":
            occupation = random.choice(occupations_premium)
        elif segment == "SME":
            occupation = random.choice(occupations_sme)
        else:
            occupation = random.choice(occupations_corporate)
        
        employer = random.choice(employers)
        
        # Income range
        if segment == "Retail":
            income = random.choice(["<30K", "30K-60K", "60K-100K", "100K-150K"])
        elif segment == "Premium":
            income = random.choice(["150K-300K", "300K-500K", "500K-1M"])
        elif segment == "SME":
            income = random.choice(["100K-300K", "300K-500K", "500K-1M", "1M-5M"])
        else:
            income = random.choice(["1M-5M", "5M-10M", ">10M"])
        
        # Onboarding date (2019-2025)
        onboarding = random_date(datetime(2019, 1, 1), datetime(2025, 6, 30))
        
        # KYC status
        kyc_status = random.choices(["Complete", "Pending", "Expired"], weights=[75, 15, 10])[0]
        
        # Last KYC review
        if kyc_status == "Complete":
            last_kyc = random_date(onboarding, datetime(2025, 6, 30))
        elif kyc_status == "Expired":
            last_kyc = random_date(onboarding, datetime(2023, 6, 30))
        else:
            last_kyc = None
        
        # Due diligence level
        if risk_rating == "High":
            dd_level = random.choices(["EDD", "CDD"], weights=[80, 20])[0]
        elif risk_rating == "Medium":
            dd_level = random.choices(["CDD", "EDD", "SDD"], weights=[70, 20, 10])[0]
        else:
            dd_level = random.choices(["SDD", "CDD"], weights=[60, 40])[0]
        
        # Account status
        acct_status = random.choices(["Active", "Dormant", "Closed"], weights=[85, 10, 5])[0]
        
        # Monthly txn volume
        if segment == "Retail":
            txn_vol = random.randint(5, 50)
        elif segment == "Premium":
            txn_vol = random.randint(20, 100)
        elif segment == "SME":
            txn_vol = random.randint(50, 200)
        else:
            txn_vol = random.randint(100, 500)
        
        records.append({
            "customer_id": cid,
            "full_name": full_name,
            "id_type": id_type,
            "id_number": id_number,
            "nationality": nationality,
            "date_of_birth": dob.strftime("%Y-%m-%d"),
            "occupation": occupation,
            "employer_name": employer,
            "annual_income_range": income,
            "risk_rating": risk_rating,
            "customer_segment": segment,
            "onboarding_date": onboarding.strftime("%Y-%m-%d"),
            "last_kyc_review_date": last_kyc.strftime("%Y-%m-%d") if last_kyc else None,
            "kyc_status": kyc_status,
            "expected_monthly_txn_volume": txn_vol,
            "due_diligence_level": dd_level,
            "account_status": acct_status,
            "pep_flag": cid in pep_ids,
            "sanctions_flag": cid in sanctions_ids
        })
    
    return pd.DataFrame(records)


# =============================================================================
# 2. KYC DOCUMENTS (400+ records)
# =============================================================================

def generate_kyc_documents(customers_df, n=420):
    print(f"Generating {n} KYC documents...")
    
    doc_types = ["National_ID", "Passport", "Proof_of_Address", "Proof_of_Income",
                 "Bank_Statement", "Business_Registration"]
    verification_methods = ["Manual", "Automated", "Third_Party"]
    
    records = []
    customer_ids = customers_df["customer_id"].tolist()
    doc_id_counter = 1
    
    # Each customer gets 2-4 documents
    for cid in customer_ids:
        n_docs = random.randint(2, 4)
        selected_types = random.sample(doc_types, min(n_docs, len(doc_types)))
        
        # Ensure C-104 has expired documents
        if cid == "C-104":
            selected_types = ["National_ID", "Passport", "Proof_of_Address", "Proof_of_Income"]
        
        for doc_type in selected_types:
            # Determine status
            if cid == "C-104":
                doc_status = random.choices(["Expired", "Missing", "Valid"], weights=[60, 20, 20])[0]
            else:
                doc_status = random.choices(["Valid", "Expired", "Missing", "Pending"],
                                            weights=[70, 15, 8, 7])[0]
            
            # Issue date
            issue = random_date(datetime(2018, 1, 1), datetime(2024, 6, 30))
            
            # Expiry date
            if doc_type in ["National_ID", "Passport"]:
                expiry = issue + timedelta(days=365 * random.randint(3, 10))
            elif doc_type == "Business_Registration":
                expiry = issue + timedelta(days=365 * random.randint(1, 3))
            else:
                expiry = issue + timedelta(days=365 * random.randint(1, 2))
            
            # Last verified
            if doc_status in ["Valid", "Expired"]:
                last_verified = random_date(issue, min(expiry, datetime(2025, 6, 30)))
            elif doc_status == "Pending":
                last_verified = None
            else:
                last_verified = None
            
            records.append({
                "document_id": f"DOC-{doc_id_counter:05d}",
                "customer_id": cid,
                "document_type": doc_type,
                "document_status": doc_status,
                "issue_date": issue.strftime("%Y-%m-%d"),
                "expiry_date": expiry.strftime("%Y-%m-%d"),
                "last_verified_date": last_verified.strftime("%Y-%m-%d") if last_verified else None,
                "file_reference": f"/kyc_docs/{cid}/{doc_type.lower()}_{doc_id_counter}.pdf",
                "verification_method": random.choice(verification_methods)
            })
            doc_id_counter += 1
    
    # Ensure we have at least n records
    while len(records) < n:
        cid = random.choice(customer_ids)
        doc_type = random.choice(doc_types)
        issue = random_date(datetime(2020, 1, 1), datetime(2024, 12, 31))
        expiry = issue + timedelta(days=365 * random.randint(1, 5))
        
        records.append({
            "document_id": f"DOC-{doc_id_counter:05d}",
            "customer_id": cid,
            "document_type": doc_type,
            "document_status": random.choices(["Valid", "Expired", "Missing", "Pending"],
                                               weights=[70, 15, 8, 7])[0],
            "issue_date": issue.strftime("%Y-%m-%d"),
            "expiry_date": expiry.strftime("%Y-%m-%d"),
            "last_verified_date": random_date(issue, min(expiry, datetime(2025, 6, 30))).strftime("%Y-%m-%d"),
            "file_reference": f"/kyc_docs/{cid}/{doc_type.lower()}_{doc_id_counter}.pdf",
            "verification_method": random.choice(verification_methods)
        })
        doc_id_counter += 1
    
    return pd.DataFrame(records[:n])


# =============================================================================
# 3. TRANSACTIONS (2000+ records)
# =============================================================================

def generate_transactions(customers_df, n=2200):
    print(f"Generating {n} transactions...")
    
    currencies = ["MYR", "USD", "SGD", "IDR", "THB", "EUR", "GBP", "CNY", "JPY", "AUD"]
    channels = ["Branch", "Online", "Mobile", "Wire", "ATM"]
    txn_types = ["Deposit", "Withdrawal", "Transfer", "Remittance", "FX_Trade"]
    statuses = ["Completed", "Pending", "Failed", "Reversed"]
    
    # Counterparty data
    countries = ["Malaysia", "Singapore", "Indonesia", "Thailand", "Philippines",
                 "Vietnam", "China", "India", "Japan", "Australia", "United Kingdom",
                 "United States", "UAE", "Saudi Arabia", "South Korea", "Taiwan",
                 "Hong Kong", "Germany", "France", "Netherlands", "Iran", "North Korea",
                 "Myanmar", "Cambodia", "Laos", "Pakistan", "Bangladesh", "Sri Lanka",
                 "Nigeria", "Russia", "Brazil", "Mexico", "Canada", "Italy", "Spain"]
    
    high_risk_countries = ["Iran", "North Korea", "Myanmar", "Cambodia", "Laos", "Nigeria", "Russia"]
    
    banks = ["CIMB Bank", "Maybank", "Public Bank", "RHB Bank", "Hong Leong Bank",
             "Ambank", "Bank Islam", "Alliance Bank", "Affin Bank", "UOB Malaysia",
             "OCBC Bank", "HSBC Malaysia", "Standard Chartered", "Citibank Malaysia",
             "BNP Paribas", "Deutsche Bank", "JPMorgan Chase", "Bank of America",
             "Barclays", "DBS Bank", "OCBC Singapore", "UOB Singapore",
             "Bank Negara Indonesia", "Bank Rakyat Indonesia", "Bangkok Bank",
             "Kasikorn Bank", "Siam Commercial Bank", "Bank of China", "ICBC",
             "MUFG Bank", "ANZ Bank", "Westpac", "RBC", "TD Bank", "Santander",
             "BNM (Central Bank)", "MIDF", "EXIM Bank", "SME Bank", "Agrobank"]
    
    counterparties = ["ABC Trading Sdn Bhd", "XYZ Manufacturing", "Global Logistics Sdn Bhd",
                      "Sunrise Construction", "Metro Holdings", "Pacific Ventures",
                      "Emerald Properties", "Golden Harvest Agro", "Silver Line Transport",
                      "Diamond Tech Solutions", "Platinum Resources", "Titan Energy Sdn Bhd",
                      "Apex Pharma", "MedCare Supplies", "Fresh Mart Supermarket",
                      "Smart Electronics", "Auto Parts Center", "BuildMart Hardware",
                      "Greenfield Plantation", "Royal Catering Sdn Bhd",
                      "Jaya Shipping", "Meridian Oil & Gas", "Nusantara Trading",
                      "Asia Pacific Telecom", "Horizon Aviation",
                      "Seoul Electronics Co Ltd", "Tokyo Trading Corp", "Shanghai Imports",
                      "Dubai General Trading", "Singapore Logistics Pte Ltd",
                      "Jakarta Wholesale", "Bangkok Fresh Produce", "Ho Chi Minh Exports",
                      "Mumbai Textiles Ltd", "Karachi Trading Co", "Colombo Spices",
                      "Nairobi Exports", "Casablanca Foods", "Istanbul Textiles",
                      "Tehran Commercial Co", "Pyongyang Corp", "Yangon Trading",
                      "Phnom Penh Holdings", "Vientiane Imports", "Lagos Enterprises",
                      "Moscow Energy Corp", "Sao Paulo Exports", "Mexico City Traders",
                      "Toronto Imports", "Rome Trading Co", "Madrid Foods SA"]
    
    records = []
    customer_ids = customers_df["customer_id"].tolist()
    segment_map = dict(zip(customers_df["customer_id"], customers_df["customer_segment"]))
    
    # Generate transactions over 6 months (Jan-June 2025)
    start_date = datetime(2025, 1, 1)
    end_date = datetime(2025, 6, 30, 23, 59, 59)
    
    for i in range(n):
        cid = random.choice(customer_ids)
        segment = segment_map[cid]
        
        # Amount based on segment
        if segment == "Retail":
            amount = round(random.uniform(100, 50000), 2)
        elif segment == "Premium":
            amount = round(random.uniform(5000, 500000), 2)
        elif segment == "SME":
            amount = round(random.uniform(10000, 2000000), 2)
        else:
            amount = round(random.uniform(50000, 5000000), 2)
        
        # Currency
        if random.random() < 0.65:
            currency = "MYR"
        else:
            currency = random.choice(currencies[1:])
        
        # Timestamp
        txn_time = random_date(start_date, end_date)
        hour = random.randint(7, 22)
        minute = random.randint(0, 59)
        second = random.randint(0, 59)
        txn_time = txn_time.replace(hour=hour, minute=minute, second=second)
        
        # Counterparty
        cp_country = random.choices(countries, weights=[20, 8, 7, 6, 4, 3, 5, 3, 3, 2, 2, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])[0]
        cp_name = random.choice(counterparties)
        cp_bank = random.choice(banks)
        
        # Channel and type
        channel = random.choice(channels)
        txn_type = random.choice(txn_types)
        status = random.choices(statuses, weights=[85, 8, 5, 2])[0]
        
        # Risk flags
        risk_flags = []
        
        # High amount flag
        if (segment == "Retail" and amount > 30000) or \
           (segment == "Premium" and amount > 200000) or \
           (segment == "SME" and amount > 1000000) or \
           (segment == "Corporate" and amount > 3000000):
            risk_flags.append("high_amount")
        
        # High risk country
        if cp_country in high_risk_countries:
            risk_flags.append("high_risk_country")
        
        # Structuring (round amounts, just below thresholds)
        if amount in [49999.99, 49999.00, 49900.00, 99999.99, 99999.00, 4999.99]:
            risk_flags.append("structuring")
        
        # Rapid movement (we'll add this for ~2% of transactions)
        if random.random() < 0.02:
            risk_flags.append("rapid_movement")
        
        records.append({
            "transaction_id": f"TXN-{i+1:07d}",
            "customer_id": cid,
            "amount": amount,
            "currency": currency,
            "timestamp": txn_time.strftime("%Y-%m-%dT%H:%M:%S"),
            "counterparty_name": cp_name,
            "counterparty_country": cp_country,
            "counterparty_bank": cp_bank,
            "channel": channel,
            "transaction_type": txn_type,
            "status": status,
            "risk_flags": json.dumps(risk_flags)
        })
    
    return pd.DataFrame(records)


# =============================================================================
# 4. CASES (30 records)
# =============================================================================

def generate_cases(customers_df, n=30):
    print(f"Generating {n} cases...")
    
    case_types = ["AML_Alert", "KYC_Deficiency", "EDD_Required", "STR_Review", "Regulatory_Report"]
    severities = ["Low", "Medium", "High", "Critical"]
    statuses = ["Open", "In_Progress", "Pending_Approval", "Closed", "Escalated"]
    owners = ["Sarah Tan", "Ahmad Ibrahim", "Rajesh Kumar", "Li Wei Chen", "Nurul Aminah",
              "Khairul Anwar", "Priya Sharma", "Michael Ong", "Faridah Hassan",
              "Vincent Lim", "Aisyah Rahman", "Deepak Menon"]
    
    descriptions = {
        "AML_Alert": [
            "Multiple cash deposits just below reporting threshold within 48 hours",
            "Unusual wire transfer to high-risk jurisdiction with no clear business purpose",
            "Transaction pattern inconsistent with customer profile and stated occupation",
            "Rapid movement of funds through multiple accounts within short timeframe",
            "Customer received multiple third-party transfers with round-figure amounts",
            "Cross-border remittance to sanctioned entity identified during screening",
            "Structuring detected: 5 deposits of RM49,999 over 3-day period",
            "High-volume cash transactions inconsistent with customer declared income",
            "Funds received from cryptocurrency exchange with no KYC documentation",
            "Layering pattern detected: funds moved through 4 intermediary accounts"
        ],
        "KYC_Deficiency": [
            "Customer National ID expired 6 months ago, no renewal submitted",
            "Proof of address document rejected - not within last 3 months",
            "Missing beneficial ownership declaration for corporate account",
            "Source of wealth documentation insufficient for high-risk customer",
            "EDD review overdue by 90 days for PEP-flagged customer",
            "Business registration certificate expired, renewal pending",
            "Customer occupation changed but bank records not updated",
            "Missing politically exposed person declaration form",
            "Risk rating reassessment not conducted within required timeframe",
            "Customer due diligence file incomplete - missing field verification"
        ],
        "EDD_Required": [
            "Customer appointed to senior government position - PEP status triggered",
            "Sanctions screening alert on counterparty requires enhanced review",
            "Customer business expanding to high-risk jurisdictions",
            "Unusual transaction volume increase of 400% month-over-month",
            "Customer linked to adverse media coverage regarding corruption investigation",
            "Complex ownership structure identified requiring UBO verification",
            "Customer acquired by foreign entity from high-risk country",
            "NGO customer receiving funds from unclear sources",
            "Cash-intensive business with no audit trail for source of funds",
 "Customer trading in high-risk sectors: precious metals and gemstones"
        ],
        "STR_Review": [
            "Suspicious Transaction Report filed - review of case file initiated",
            "BNM request for additional information on filed STR",
            "Law enforcement inquiry received regarding customer transactions",
            "STR quality review: insufficient narrative in initial filing",
            "Follow-up STR required based on continued suspicious activity",
            "STR filing deadline approaching - urgent review required",
            "Multiple STRs filed on same customer network within 30 days",
            "STR referred to Financial Intelligence Unit for further action",
            "Quarterly STR trend analysis flagged customer for review",
            "Internal audit identified gaps in STR investigation process"
        ],
        "Regulatory_Report": [
            "CBNK report submission required for large cross-border transaction",
            "Monthly CTR compilation due for cash transaction monitoring",
            "Annual AML program report to senior management pending",
            "Regulatory examination finding: gap in transaction monitoring",
            "BNM directive response required: enhanced controls implementation",
            "FATF mutual evaluation preparation: compliance gap analysis",
            "Reporting obligation triggered under Section 14 AMLA",
            "Overseas branch regulatory report requires head office review",
            "Quarterly compliance metrics report overdue",
            "New regulatory requirement: transaction reporting threshold change"
        ]
    }
    
    root_causes = [
        "Inadequate customer due diligence at onboarding",
        "Expired documentation not flagged by system",
        "Transaction monitoring rule threshold set too high",
        "Customer risk profile not updated after material change",
        "Staff training gap on high-risk jurisdiction identification",
        "System limitation: manual review process too slow",
        "Customer provided false information during onboarding",
        "Complex ownership structure obscured beneficial owner",
        "Cross-border transaction screening delay",
        "Inadequate ongoing monitoring frequency",
        "Third-party KYC data provider issue",
        "Regulatory change not yet implemented in systems",
        "Resource constraint: compliance team understaffed",
        "Technology gap: legacy system cannot support real-time screening",
        "Customer did not respond to bank request for information"
    ]
    
    recommended_actions = [
        "Conduct enhanced due diligence review and update risk rating",
        "Request updated documentation from customer within 14 days",
        "Freeze account pending resolution of compliance concerns",
        "File Suspicious Transaction Report with Bank Negara Malaysia",
        "Escalate to MLRO for senior management decision",
        "Terminate customer relationship after regulatory consultation",
        "Implement enhanced ongoing monitoring at quarterly frequency",
        "Conduct site visit to verify business operations",
        "Obtain third-party source of wealth verification",
        "Update transaction monitoring rules to capture similar patterns",
        "Issue formal warning letter to customer",
        "Conduct staff retraining on identification of {case_type}",
        "Engage external consultant for complex case review",
        "Prepare detailed regulatory response with remediation plan",
        "Implement system enhancement for automated detection"
    ]
    
    records = []
    customer_ids = customers_df["customer_id"].tolist()
    
    for i in range(n):
        cid = random.choice(customer_ids)
        case_type = random.choice(case_types)
        severity = random.choices(severities, weights=[25, 35, 30, 10])[0]
        status = random.choices(statuses, weights=[25, 25, 15, 25, 10])[0]
        
        # Risk score based on severity
        if severity == "Critical":
            risk_score = random.randint(80, 100)
        elif severity == "High":
            risk_score = random.randint(60, 85)
        elif severity == "Medium":
            risk_score = random.randint(35, 65)
        else:
            risk_score = random.randint(10, 40)
        
        created = random_date(datetime(2024, 6, 1), datetime(2025, 6, 15))
        due = created + timedelta(days=random.randint(7, 60))
        updated = random_date(created, min(datetime(2025, 6, 30), due))
        
        desc = random.choice(descriptions[case_type])
        root = random.choice(root_causes)
        action = random.choice(recommended_actions).format(case_type=case_type.lower())
        
        records.append({
            "case_id": f"CASE-{i+1:04d}",
            "customer_id": cid,
            "case_type": case_type,
            "severity": severity,
            "status": status,
            "owner": random.choice(owners),
            "risk_score": risk_score,
            "created_at": created.strftime("%Y-%m-%dT%H:%M:%S"),
            "updated_at": updated.strftime("%Y-%m-%dT%H:%M:%S"),
            "due_date": due.strftime("%Y-%m-%d"),
            "description": desc,
            "root_cause": root,
            "recommended_action": action
        })
    
    return pd.DataFrame(records)


# =============================================================================
# 5. AUDIT LOGS (100 records)
# =============================================================================

def generate_audit_logs(cases_df, n=100):
    print(f"Generating {n} audit logs...")
    
    actions = ["Case_Created", "Evidence_Validated", "Risk_Calculated", "Report_Generated",
               "Approval_Requested", "Approved", "Rejected", "Escalated", "Closed"]
    actor_types = ["Agent", "Human", "System"]
    
    agent_ids = ["AGENT-AI-001", "AGENT-AI-002", "AGENT-AI-003", "AGENT-AI-004"]
    human_ids = ["sarah.tan", "ahmad.ibrahim", "rajesh.kumar", "liwei.chen",
                 "nurul.aminah", "khairul.anwar", "priya.sharma", "michael.ong",
                 "faridah.hassan", "vincent.lim", "aisyah.rahman", "deepak.menson"]
    system_ids = ["SYS-TXN-MON", "SYS-KYC-VAL", "SYS-SANCTION", "SYS-ALERT",
                  "SYS-REPORT", "SYS-WORKFLOW", "SYS-NOTIFY"]
    
    detail_templates = {
        "Case_Created": [
            "Case automatically created from transaction monitoring alert #{alert_id}",
            "Manual case creation by compliance officer for customer review",
            "Case created following regulatory examination finding",
            "Batch case creation for quarterly high-risk customer review",
            "Case created from PEP screening alert on customer"
        ],
        "Evidence_Validated": [
            "KYC documents verified: National ID, Proof of Address valid",
            "Transaction history reviewed: 6 months of data analyzed",
            "Sanctions screening cleared for all counterparties",
            "Source of wealth documentation verified by compliance",
            "Beneficial ownership structure confirmed via registry search",
            "Adverse media check completed: no negative findings",
            "Enhanced due diligence file reviewed and validated"
        ],
        "Risk_Calculated": [
            "Risk score computed: {risk_score}/100 based on risk model v3.2",
            "Customer risk rating updated from {old_rating} to {new_rating}",
            "Transaction risk assessment: {risk_level} risk level assigned",
            "Geographic risk factor: exposure to {country} rated {rating}",
            "Composite risk score: behavioral + geographic + product risk"
        ],
        "Report_Generated": [
            "Suspicious Transaction Report generated for case review",
            "KYC deficiency report created for customer file",
            "Risk assessment report compiled for MLRO review",
            "Regulatory report CBNK-{report_id} prepared for submission",
            "Management summary report generated for compliance committee"
        ],
        "Approval_Requested": [
            "Case closure approval requested from team lead",
            "STR filing approval requested from MLRO",
            "Customer relationship termination approval requested",
            "Enhanced due diligence plan approval requested",
            "Regulatory response approval requested from senior management"
        ],
        "Approved": [
            "Case closure approved by {approver}",
            "STR filing approved for submission to BNM",
            "Enhanced due diligence plan approved",
            "Customer account restriction approved",
            "Regulatory response approved for submission"
        ],
        "Rejected": [
            "Case closure rejected: additional evidence required",
            "STR filing rejected: insufficient supporting documentation",
            "EDD plan rejected: needs more detailed investigation",
            "Account restriction rejected: review risk assessment first",
            "Proposal rejected: escalate to senior management instead"
        ],
        "Escalated": [
            "Case escalated to MLRO for senior review",
            "Escalated to legal team for regulatory guidance",
            "Escalated to senior management: potential reputational risk",
            "Escalated to BNM: mandatory reporting triggered",
            "Case escalated: complex cross-border transaction pattern"
        ],
        "Closed": [
            "Case closed: no suspicious activity identified",
            "Case closed after successful STR filing",
            "Case closed: customer provided satisfactory documentation",
            "Case closed: risk mitigated through enhanced monitoring",
            "Case closed with recommendation for ongoing surveillance"
        ]
    }
    
    evidence_refs = ["EVID-001", "EVID-002", "EVID-003", "EVID-004", "EVID-005",
                     "DOC-REF-001", "DOC-REF-002", "SCREENSHOT-001", "SCREENSHOT-002",
                     "AUDIT-TRAIL-001", "AUDIT-TRAIL-002", "BNM-FORM-001", "BNM-FORM-002",
                     "INTERNAL-MEMO-001", "KYC-PACKAGE-001", "TXN-EXTRACT-001",
                     "RISK-MODEL-OUTPUT-001", "PEP-SCREEN-RESULT-001", "SANCTIONS-CHECK-001",
                     "ADR-MEDIA-SEARCH-001", "UBO-DECLARATION-001", "SOF-DOCUMENT-001"]
    
    records = []
    case_ids = cases_df["case_id"].tolist()
    
    # Ensure each case has at least 2 audit entries
    log_entries = []
    for case_id in case_ids:
        n_entries = random.randint(2, 5)
        for _ in range(n_entries):
            log_entries.append(case_id)
    
    # Add remaining entries randomly
    while len(log_entries) < n:
        log_entries.append(random.choice(case_ids))
    
    log_entries = log_entries[:n]
    
    for i, case_id in enumerate(log_entries):
        actor_type = random.choices(actor_types, weights=[40, 40, 20])[0]
        
        if actor_type == "Agent":
            actor_id = random.choice(agent_ids)
        elif actor_type == "Human":
            actor_id = random.choice(human_ids)
        else:
            actor_id = random.choice(system_ids)
        
        action = random.choice(actions)
        
        # Timestamp
        case_row = cases_df[cases_df["case_id"] == case_id].iloc[0]
        created = datetime.strptime(case_row["created_at"], "%Y-%m-%dT%H:%M:%S")
        txn_time = random_date(created, datetime(2025, 6, 30))
        
        # Details
        detail_template = random.choice(detail_templates[action])
        details = detail_template.format(
            alert_id=random.randint(1000, 9999),
            risk_score=random.randint(30, 95),
            old_rating=random.choice(["Low", "Medium", "High"]),
            new_rating=random.choice(["Low", "Medium", "High"]),
            risk_level=random.choice(["Low", "Medium", "High", "Critical"]),
            country=random.choice(["Iran", "Myanmar", "Singapore", "Indonesia", "China"]),
            rating=random.choice(["Low", "Medium", "High"]),
            report_id=random.randint(10000, 99999),
            approver=random.choice(["MLRO", "Head of Compliance", "Branch Manager"])
        )
        
        records.append({
            "event_id": f"EVT-{i+1:05d}",
            "case_id": case_id,
            "actor_type": actor_type,
            "actor_id": actor_id,
            "action": action,
            "timestamp": txn_time.strftime("%Y-%m-%dT%H:%M:%S"),
            "details": details,
            "evidence_reference": random.choice(evidence_refs)
        })
    
    # Sort by timestamp
    df = pd.DataFrame(records)
    df = df.sort_values("timestamp").reset_index(drop=True)
    df["event_id"] = [f"EVT-{i+1:05d}" for i in range(len(df))]
    
    return df


# =============================================================================
# 6. EVIDENCE CHECKLIST (50 records)
# =============================================================================

def generate_evidence_checklist(n=50):
    print(f"Generating {n} evidence checklist items...")
    
    case_types = ["AML_Alert", "KYC_Deficiency", "EDD_Required", "STR_Review", "Regulatory_Report"]
    
    evidence_types = [
        "Customer_Identification_Document",
        "Proof_of_Address",
        "Proof_of_Income",
        "Bank_Statement",
        "Business_Registration",
        "UBO_Declaration",
        "Source_of_Wealth_Documentation",
        "PEP_Screening_Result",
        "Sanctions_Screening_Result",
        "Adverse_Media_Search",
        "Transaction_History_Analysis",
        "Risk_Assessment_Form",
        "EDD_Questionnaire",
        "Suspicious_Transaction_Report",
        "Case_Narrative",
        "Investigation_Worksheet",
        "Customer_Interview_Notes",
        "Third_Party_Verification",
        "Legal_Opinion",
        "Regulatory_Correspondence"
    ]
    
    source_systems = ["KYC_System", "Transaction_Monitoring", "Sanctions_Screening",
                      "Document_Management", "Case_Management", "Risk_Rating_Engine",
                      "PEP_Database", "Adverse_Media_Feed", "Core_Banking", "Reporting_Platform"]
    
    records = []
    used_combos = set()
    
    for case_type in case_types:
        # Each case type gets 8-12 evidence requirements
        n_items = random.randint(8, 12)
        selected_evidences = random.sample(evidence_types, min(n_items, len(evidence_types)))
        
        for ev_type in selected_evidences:
            combo = (case_type, ev_type)
            if combo in used_combos:
                continue
            used_combos.add(combo)
            
            mandatory = random.choices([True, False], weights=[70, 30])[0]
            
            if mandatory:
                status = random.choices(["Available", "Missing", "Pending"], weights=[75, 15, 10])[0]
            else:
                status = random.choices(["Available", "Missing", "Not_Applicable"], weights=[40, 30, 30])[0]
            
            records.append({
                "case_type": case_type,
                "evidence_type": ev_type,
                "mandatory_flag": mandatory,
                "source_system": random.choice(source_systems),
                "availability_status": status
            })
    
    # Ensure we have at least n records
    while len(records) < n:
        case_type = random.choice(case_types)
        ev_type = random.choice(evidence_types)
        combo = (case_type, ev_type)
        if combo in used_combos:
            continue
        used_combos.add(combo)
        
        records.append({
            "case_type": case_type,
            "evidence_type": ev_type,
            "mandatory_flag": random.choices([True, False], weights=[70, 30])[0],
            "source_system": random.choice(source_systems),
            "availability_status": random.choice(["Available", "Missing", "Pending", "Not_Applicable"])
        })
    
    return pd.DataFrame(records[:n])


# =============================================================================
# MAIN EXECUTION
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("RegIntel AI - Synthetic Data Generator for CIMB Bank Berhad")
    print("=" * 60)
    
    # 1. Customers
    customers_df = generate_customers(200)
    save_datasets(customers_df, "customers")
    print(f"  -> customers.csv + customers.json ({len(customers_df)} records)")
    
    # 2. KYC Documents
    kyc_df = generate_kyc_documents(customers_df, 420)
    save_datasets(kyc_df, "kyc_documents")
    print(f"  -> kyc_documents.csv + kyc_documents.json ({len(kyc_df)} records)")
    
    # 3. Transactions
    txn_df = generate_transactions(customers_df, 2200)
    save_datasets(txn_df, "transactions")
    print(f"  -> transactions.csv + transactions.json ({len(txn_df)} records)")
    
    # 4. Cases
    cases_df = generate_cases(customers_df, 30)
    save_datasets(cases_df, "cases")
    print(f"  -> cases.csv + cases.json ({len(cases_df)} records)")
    
    # 5. Audit Logs
    audit_df = generate_audit_logs(cases_df, 100)
    save_datasets(audit_df, "audit_logs")
    print(f"  -> audit_logs.csv + audit_logs.json ({len(audit_df)} records)")
    
    # 6. Evidence Checklist
    evidence_df = generate_evidence_checklist(50)
    save_datasets(evidence_df, "evidence_checklist")
    print(f"  -> evidence_checklist.csv + evidence_checklist.json ({len(evidence_df)} records)")
    
    print("=" * 60)
    print("All datasets generated successfully!")
    print(f"Output directory: {OUTPUT_DIR}")
    print("=" * 60)
