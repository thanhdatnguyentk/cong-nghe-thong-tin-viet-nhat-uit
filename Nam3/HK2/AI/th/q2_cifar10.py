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

MODELNAME = "cifar10.model"
EPOCH = 10
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
print("Device:", DEVICE)

class CIFAR10(nn.Module):
    def __init__(self):
        super(CIFAR10, self).__init__()
        # Input: 3 channels * 32 * 32 pixels = 3072
        self.l1 = nn.Linear(3072, 300)
        self.l2 = nn.Linear(300, 300)
        self.l3 = nn.Linear(300, 10)

    def forward(self, x):
        h = F.relu(self.l1(x))
        h = F.relu(self.l2(h))
        y = self.l3(h)
        return y

def train():
    model = CIFAR10().to(DEVICE)
    optimizer = torch.optim.Adam(model.parameters())
    for epoch in range(EPOCH):
        loss = 0
        for images, labels in train_loader:
            images = images.view(-1, 3072).to(DEVICE) # Đổi thành 3072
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
    model = CIFAR10().to(DEVICE)
    model.load_state_dict(torch.load(MODELNAME, weights_only=True))
    model.eval()
    for images, labels in test_loader:
        images = images.view(-1, 3072).to(DEVICE) # Đổi thành 3072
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