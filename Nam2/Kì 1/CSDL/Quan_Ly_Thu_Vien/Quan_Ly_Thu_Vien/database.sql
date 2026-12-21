CREATE TABLE Sach (
	MaSach char(10) PRIMARY KEY,
	TenSach NVARCHAR(100),
	TacGia CHAR(10),
	TheLoai CHAR(10),
	NamXuatBan INT,
	SoLuong INT
)

CREATE TABLE TacGia(
	MaTacGia char(10) PRIMARY KEY,
	TenTacGia NVARCHAR(100),
	QuocTich NVARCHAR(100)
)

CREATE TABLE TheLoai(
	MaTheLoai char(10) primary key,
	TenTheLoai nvarchar(100)
)

create table DocGia(
	MaDocGia char(10) primary key,
	TenDocGia nvarchar(100),
	NgaySinh date,
	DiaChi nvarchar(100),
)

create table MuonTra(
	MaMuon char(10) primary key,
	MaSach char(10),
	MaDocGia char(10),
	NgayMuon date,
	NgayTraDuKien date,
	DaTra bit,
)
ALTER TABLE Sach
ADD CONSTRAINT FK_Sach_TacGia
FOREIGN KEY(TacGia) REFERENCES TacGia(MaTacGia)

alter table Sach add constraint FK_Sach_TheLoai foreign key(TheLoai) references TheLoai(MaTheLoai)

alter table MuonTra add constraint FK_MuonTra_MaSach foreign key(MaSach) references Sach(MaSach)

alter table MuonTra add constraint FK_MuonTra_MaDocGia foreign key(MaDocGia) references DocGia(MaDocGia)

create table TraSach(
	MaSach char(10),
	MaMuon char(10),
)
alter table TraSach add constraint FK_TraSach_MaSach foreign key(MaSach) references Sach(MaSach)
alter table TraSach add constraint FK_TraSach_MaMuon foreign key(MaMuon) references MuonTra(MaMuon)

create index idx_MaSach on Sach(MaSach)


