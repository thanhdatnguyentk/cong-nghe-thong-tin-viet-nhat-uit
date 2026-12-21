class PhanSo:
    tu = None
    mau = None
    def nhap(self):
        a, b = [int(x) for x in input().split()]
        self.tu = a
        self.mau = b
        pass
    def xuat(self):
        print(f"{self.tu} / {self.mau}")
        pass
    def giatri(self):
        print(self.tu / self.mau)
        pass
    
    def __add__(self, a):
        return self.tu * a.mau + a.tu * self.mau , self.mau * a.mau
    
    def __sub__(self, a):
        return self.tu * a.mau - a.tu * self.mau , self.mau * a.mau
    
    def __mul__(self, a):
        return self.tu * a.tu , self.mau * a.mau
    
    def __truediv__(self, a):
        return self.tu * a.mau , self.mau * a.tu

a = PhanSo()
a.nhap()
b = PhanSo()
b.nhap()
print(a + b)
c = a - b
print(c)

    