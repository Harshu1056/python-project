import pandas as pd
from helper import extract_data_from_folder
from db import save_to_mysql, save_to_local_sqlite

folder_path = "./pdfs"
csv_output_file = "./output/result.csv"

df = extract_data_from_folder(folder_path)

if not df.empty:
    df.to_csv(csv_output_file, index=False, encoding='utf-8-sig')
    print(f" Extraction complete. Results saved to {csv_output_file}")

    save_to_mysql(df)

    save_to_local_sqlite(df, db_path="./output/student_results.db")

else:
    print("Please check the PDF files or folder path.")































