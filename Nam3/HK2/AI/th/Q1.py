import numpy as np
import matplotlib.pyplot as plt
import torch
import torch.nn.functional as F
import torchvision as tv

train_dataset = tv.datasets.MNIST(root="./",
                                  train=True,
                                  transform=tv.transforms.ToTensor(),
                                  download=True)

test_dataset = tv.datasets.MNIST(root="./",
                                  train=False,
                                  transform=tv.transforms.ToTensor(),
                                  download=True)

train_loader = torch.utils.data.DataLoader(dataset=train_dataset,
                                           batch_size=100,
                                           shuffle=True)

test_loader = torch.utils.data.DataLoader(dataset=test_dataset,
                                         batch_size=100,
                                         shuffle=False)

l1 = torch.nn.Linear(784, 300)
l2 = torch.nn.Linear(300, 10)
params = list(l1.parameters()) + list(l2.parameters())
optimizer = torch.optim.Adam(params)

def mynet(x):
  h = F.relu(l1(x))
  y = l2(h)
  return y

for e in range(10):
  loss = 0
  for images, labels in train_loader:
    images = images.view(-1, 28 * 28)
    optimizer.zero_grad()
    y = mynet(images)
    batchloss = F.cross_entropy(y, labels)
    batchloss.backward()
    optimizer.step()
    loss = loss + batchloss.item()
  print("epoch: ", e, "loss: ", loss)

correct = 0
total = len(test_loader.dataset)
for images, labels in test_loader:
  images = images.view(-1, 28 * 28)
  y = mynet(images)
  pred_labels = y.max(dim=1)[1]
  correct = correct + (pred_labels == labels).sum()

print("correct: ", correct.item())
print("total: ", total)
print("accuracy: ", correct.item() / total)