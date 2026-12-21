import torch
import torch.nn as nn

linear = nn.Linear(3, 2)
# Fix weight để test dễ hơn
with torch.no_grad():
    linear.weight.copy_(torch.tensor([[0.1, 0.2, 0.3], [0.4, 0.5, 0.6]]))
    linear.bias.copy_(torch.tensor([0.1, 0.2]))

input_tensor = torch.tensor([[1.0, 2.0, 3.0]])
output = linear(input_tensor)
print(output) # Kết quả này dùng để điền vào JUnit