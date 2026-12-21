import os
import torch
import numpy as np
from sklearn.preprocessing import LabelEncoder
from transformers import AutoTokenizer, AutoModelForSequenceClassification, TrainingArguments, Trainer

device = "cuda" if torch.cuda.is_available() else "cpu"

# --- Load text data ---
def load_text_dataset(path):
    data = []
    labels = []
    with open(path, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip():
                parts = line.split(",", 2)  # [project], [file], text
                if len(parts) == 3:
                    project = parts[0].strip()[1:-1]  # loại bỏ [ ]
                    text = parts[2].strip()
                    data.append(text)
                    labels.append(project)
    return data, labels

text_path = "data\\extracted\\project_2_text.txt"
X_texts, y_labels = load_text_dataset(text_path)

# Encode nhãn
le = LabelEncoder()
y_encoded = le.fit_transform(y_labels)
y_encoded = torch.tensor(y_encoded, dtype=torch.long)  # ép kiểu rõ ràng

# Tokenize
tokenizer = AutoTokenizer.from_pretrained("microsoft/codebert-base")
encodings = tokenizer(
    X_texts,
    truncation=True,
    padding=True,
    max_length=128,
    return_tensors='pt'
)

# Dataset class
class UMLDataset(torch.utils.data.Dataset):
    def __init__(self, encodings, labels):
        self.encodings = encodings
        self.labels = labels

    def __getitem__(self, idx):
        item = {k: v[idx] for k, v in self.encodings.items()}
        item["labels"] = self.labels[idx]
        return item

    def __len__(self):
        return len(self.labels)

dataset = UMLDataset(encodings, y_encoded)

# Load model
model = AutoModelForSequenceClassification.from_pretrained(
    "microsoft/codebert-base",
    num_labels=len(le.classes_)
).to(device)

# Training args
training_args = TrainingArguments(
    output_dir="./results_codebert",
    num_train_epochs=3,
    per_device_train_batch_size=8,
    save_strategy="epoch",
    logging_dir="./logs_codebert",
    logging_steps=10,
)

# Trainer
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=dataset,
)

trainer.train()

# --- Optional: save model ---
model.save_pretrained("./results_codebert")
tokenizer.save_pretrained("./results_codebert")

# --- Test prediction ---
model.eval()

test_text = "class Node has methods: __init__ and attributes:"
inputs = tokenizer(test_text, return_tensors="pt").to(device)
outputs = model(**inputs)

pred = outputs.logits.argmax(dim=-1).item()
if 0 <= pred < len(le.classes_):
    print("📌 Dự đoán project:", le.inverse_transform([pred])[0])
else:
    print("⚠️ Dự đoán nằm ngoài nhãn đã huấn luyện.")
