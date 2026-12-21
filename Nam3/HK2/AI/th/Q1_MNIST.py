import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision as tv

# 1. Tải và chuẩn bị dữ liệu MNIST
train_dataset = tv.datasets.MNIST(root="./", train=True,
                                  transform=tv.transforms.ToTensor(),
                                  download=True)
test_dataset = tv.datasets.MNIST(root="./", train=False,
                                 transform=tv.transforms.ToTensor(),
                                 download=True)

train_loader = torch.utils.data.DataLoader(dataset=train_dataset,
                                           batch_size=100,
                                           shuffle=True)
test_loader = torch.utils.data.DataLoader(dataset=test_dataset,
                                          batch_size=100,
                                          shuffle=False)

# 2. Khai báo biến toàn cục
MODELNAME = "mnist.model"
EPOCH = 10
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
print("Device:", DEVICE)

# 3. Định nghĩa Mô hình Mạng Neural
class MNIST(nn.Module):
    def __init__(self):
        super(MNIST, self).__init__()
        self.l1 = nn.Linear(784, 300)
        self.l2 = nn.Linear(300, 300)
        self.l3 = nn.Linear(300, 10)

    def forward(self, x):
        h = F.relu(self.l1(x))
        h = F.relu(self.l2(h))
        y = self.l3(h)
        return y

# 4. Hàm Huấn luyện (Training)
def train():
    model = MNIST().to(DEVICE)
    optimizer = torch.optim.Adam(model.parameters())
    for epoch in range(EPOCH):
        loss = 0
        for images, labels in train_loader:
            images = images.view(-1, 28*28).to(DEVICE)
            labels = labels.to(DEVICE)
            
            optimizer.zero_grad()
            y = model(images)
            batchloss = F.cross_entropy(y, labels)
            batchloss.backward()
            optimizer.step()
            loss = loss + batchloss.item()
        print("epoch", epoch, ": loss", loss)
    torch.save(model.state_dict(), MODELNAME)

# 5. Hàm Kiểm thử (Testing)
def test():
    total = len(test_loader.dataset)
    correct = 0
    model = MNIST().to(DEVICE)
    model.load_state_dict(torch.load(MODELNAME, weights_only=True))
    model.eval()
    for images, labels in test_loader:
        images = images.view(-1, 28*28).to(DEVICE)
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