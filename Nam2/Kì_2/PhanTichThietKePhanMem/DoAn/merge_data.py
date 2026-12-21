import os
import json

PATH = "data/extracted/"
# Lấy danh sách tất cả các file text trong thư mục
json_files = [f for f in os.listdir(PATH) if f.endswith('.txt')]

#merge tất cả các file text thành một file duy nhất
merged_file_path = os.path.join(PATH, "merged_data.txt")
with open(merged_file_path, 'w', encoding='utf-8') as merged_file:
    for json_file in json_files:
        file_path = os.path.join(PATH, json_file)
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            for line in lines:
                merged_file.write(line)
        print(f"Merged {json_file} into {merged_file_path}")



