import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision as tv

train_dataset = tv.datasets.CIFAR10(root="./", train=True,
                                    transform=tv.transforms.ToTensor(),
                                    download=True)
test_dataset = tv.datasets.CIFAR10(root="./", train=False,
                                   transform=tv.transforms.ToTensor(),
                                   download=True)

train_loader = torch.utils.data.DataLoader(dataset=train_dataset,
                                           batch_size=100,
                                           shuffle=True)
test_loader = torch.utils.data.DataLoader(dataset=test_dataset,
                                          batch_size=100,
                                          shuffle=False)

MODELNAME = "cifar10_conv.model"
EPOCH = 10
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
print(DEVICE)

class CIFAR10_CONV(torch.nn.Module):
  def __init__(self):
    super(CIFAR10_CONV, self).__init__()
    self.conv = torch.nn.Conv2d(3, 32, kernel_size=3, padding=1)
    self.fc = torch.nn.Linear(32 * 32 * 32, 10)

  def forward(self, x):
    h = F.relu(self.conv(x))
    h = h.view(-1, 32 * 32 * 32)  # flatten
    y = self.fc(h)
    return y



def train():
    model = CIFAR10_CONV().to(DEVICE)
    optimizer = torch.optim.Adam(model.parameters())
    for epoch in range(EPOCH):
        loss = 0
        for images, labels in train_loader:
            # Lưu ý: KHÔNG dùng .view() ở đây để giữ nguyên tensor hình ảnh
            images = images.to(DEVICE)
            labels = labels.to(DEVICE)
            
            optimizer.zero_grad()
            y = model(images)
            batchloss = F.cross_entropy(y, labels)
            batchloss.backward()
            optimizer.step()
            loss = loss + batchloss.item()
        print("epoch", epoch, ": loss", loss)
    torch.save(model.state_dict(), MODELNAME)

def test():
    total = len(test_loader.dataset)
    correct = 0
    model = CIFAR10_CONV().to(DEVICE)
    model.load_state_dict(torch.load(MODELNAME, weights_only=True))
    model.eval()
    for images, labels in test_loader:
        # Tương tự, không dùng images.view() ở test set
        images = images.to(DEVICE)
        labels = labels.to(DEVICE)
        
        y = model(images)
        pred_labels = y.max(dim=1)[1]
        correct = correct + (pred_labels == labels).sum()
    print("correct:", correct.item())
    print("total:", total)
    print("accuracy:", (correct.item() / float(total)))

if __name__ == '__main__':
    train()
    test()