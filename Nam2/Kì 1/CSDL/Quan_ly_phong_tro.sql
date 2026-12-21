create database Quan_ly_tro
use Quan_ly_tro

create table PHONGTRO(
	MaPT char(5) not null,
	TENPT nvarchar(50),
	DienTich float,
	LoaiPT nvarchar(15),
	GiaPT money,
	TinhTrangPT nvarchar(20)
)

create table CUDAN(
	MaCD char(5) not null,
	HoTen nvarchar(50),
	CCCD nvarchar(12),
	DiaChi nvarchar(100),
	SoDT varchar(15),
	TrangThaiCD nvarchar(15)
)

create table HOPDONG(
	MaHD char(5) not null,
	MaCD char(5),
	MaPT char(5),
	NgayKy smalldatetime,
	NgayHetHan smalldatetime,
	TrangThaiHD nvarchar(20)
)

create table DICHVU(
	MaDV char(5) not null,
	TenDV nvarchar(50),
	DonGia money
)

create table PHIEUTINHTIEN(
	MaPTT char(5) not null,
	MaHD char(5),
	SoTienDichVu money,
	SoTienThuePT money,
	TongTienTT money,
	NgayTinhTien smalldatetime,
	TinhTrangTT nvarchar(20),
	PhuongThucTT nvarchar(20)
)

create table CHITIETTTDV(
	MaPTT char(5) not null,
	MaDV char(5),
	ChiSoDV float,
	ThanhTien money
)

-- add constraint
alter table PHONGTRO add constraint pk_phongtro primary key (MaPT)
alter table CUDAN add constraint pk_cudan primary key (MaCD)
alter table HOPDONG add constraint pk_hopdong primary key (MaHD)
alter table DICHVU add constraint pk_dichvu primary key (MaDV)
alter table PHIEUTINHTIEN add constraint pk_phieutinhtien primary key (MaPTT)

alter table HOPDONG add constraint fk_hd_cd foreign key (MaCD) references CUDAN(MaCD)
alter table HOPDONG add constraint fk_hd_pt foreign key (MaPT) references PHONGTRO(MaPT)
alter table PHIEUTINHTIEN add constraint fk_ptt_hd foreign key (MaHD) references HOPDONG(MaHD)
alter table CHITIETTTDV add constraint fk_ctttdv_ptt foreign key (MaPTT) references PHIEUTINHTIEN(MaPTT)
alter table CHITIETTTDV add constraint fk_ctttdv_dv foreign key (MaDV) references DICHVU(MaDV)

--cau 2
-- 1
alter table DICHVU add constraint ck_dv_dongia check (DONGIA >= 2000 and DONGIA<=500000)
--2
alter table PHONGTRO add constraint ck_lp_phongtro check(LoaiPT in ('Kiot', 'Có gác xép','Không gác xép'))
--3
create trigger trg_ist_ctdv
on CHITIETTTDV
for insert
as
begin 
	declare @NEW money, @MaPTT char(5)
	select @NEW = ThanhTien, @MaPTT = MaPTT from inserted
	update PHIEUTINHTIEN
	set SoTienDichVu = SoTienDichVu +  @NEW
	where MaPTT = @MaPTT
end
--- cau 3
--- 1
select ptt.MaPTT,MaHD, ChiSoDV, ThanhTien from PHIEUTINHTIEN ptt join CHITIETTTDV ctttdv
	on ptt.MaPTT = ctttdv.MaPTT
--- 2
select pt.MaPT, pt.TenPT from PHONGTRO pt join HOPDONG hd on pt.MaPT = hd.MaPT join PHIEUTINHTIEN ptt on ptt.MaHD = hd.MaHD
	where (LoaiPT = 'Không gác xép' and year(NgayKy) = 2024)
except
select pt.MaPT, pt.TenPT from PHONGTRO pt join HOPDONG hd on pt.MaPT = hd.MaPT join PHIEUTINHTIEN ptt on ptt.MaHD = hd.MaHD
	where (LoaiPT = 'Không gác xép' and year(NgayKy) = 2024 and PhuongThucTT = 'Chuyển khoản' and TongTienTT > 4000000)
--- 3
select MaCD, HoTen from CUDAN
where not exists (
	select * from PHONGTRO 
	where (LoaiPT = 'Kiot' and DienTich = 40 and not exists (
		select * from HOPDONG
		where (HOPDONG.MaCD =CUDAN.MaCD and HOPDONG.MaPT = PHONGTRO.MaPT)
		)
	)
)
-- cau 4
select cd.MaCD, HoTen, count(MaHD) as SoLuongHD from CUDAN cd join HOPDONG hd on cd.MaCD = hd.MaCD
	where (TrangThaiCD = 'Đã rời đi' and YEAR(NgayKy) >= 2022 and YEAR(NgayKy) <= 2024)
	group by cd.MaCD, HoTen
-- cau 5
select top 1 hd.MaHD, count(ptt.MaPTT) as SoLuongPTT from HOPDONG hd join PHIEUTINHTIEN ptt on hd.MaHD = ptt.MaHD join CHITIETTTDV ct on ct.MaPTT = ptt.MaPTT join DICHVU dv on dv.MaDV = ct.MaDV
	where (TenDV = 'Điện')
	group by hd.MaHD
	having COUNT(ptt.MaPTT) >= 2
	order by COUNT(ptt.MaPTT) ASC

-- Chèn dữ liệu mẫu vào bảng PHONGTRO
INSERT INTO PHONGTRO VALUES
('PT001', 'Phòng 1', 25.5, 'Kiot', 4000000, 'Trống'),
('PT002', 'Phòng 2', 30.0, 'Có gác xép', 4500000, 'Đã thuê'),
('PT003', 'Phòng 3', 20.0, 'Không gác xép', 3500000, 'Trống');

-- Chèn dữ liệu mẫu vào bảng CUDAN
INSERT INTO CUDAN VALUES
('CD001', 'Nguyễn Văn A', '123456789', 'Hà Nội', '0987654321', 'Còn ở'),
('CD002', 'Trần Thị B', '987654321', 'Hồ Chí Minh', '0912345678', 'Đã rời đi');

-- Chèn dữ liệu mẫu vào bảng HOPDONG
INSERT INTO HOPDONG VALUES
('HD001', 'CD001', 'PT002', '2024-01-01', '2025-01-01', 'Còn hiệu lực'),
('HD002', 'CD002', 'PT003', '2023-06-01', '2024-06-01', 'Hết hạn');

-- Chèn dữ liệu mẫu vào bảng DICHVU
INSERT INTO DICHVU VALUES
('DV001', 'Điện', 3000),
('DV002', 'Nước', 10000);

-- Chèn dữ liệu mẫu vào bảng PHIEUTINHTIEN
-- Chèn dữ liệu mẫu vào bảng PHIEUTINHTIEN
INSERT INTO PHIEUTINHTIEN VALUES
('PTT01', 'HD001', 50000,4000000, 4050000, '2024-12-31', 'Đã thanh toán', 'Chuyển khoản'),
('PTT02', 'HD002', 70000,4500000, 4570000, '2023-11-30', 'Chưa thanh toán', 'Tiền mặt');

select * from PHIEUTINHTIEN
-- Chèn dữ liệu mẫu vào bảng CHITIETTINDV
INSERT INTO CHITIETTTDV VALUES
('PTT02', 'DV001', 50, 150000),
('PTT02', 'DV002', 20, 200000);

INSERT INTO PHONGTRO VALUES
('PT005', 'Phòng 3', 20.0, 'Không gác xép', 3500000, 'Trống'),
('PT006', 'Phòng 4', 25.0, 'Không gác xép', 4000000, 'Đã thuê');

INSERT INTO CUDAN VALUES
('CD005', 'Nguyễn Thị C', '456789123', 'Hà Nội', '0909090909', 'Còn ở'),
('CD006', 'Phạm Văn D', '789123456', 'Đà Nẵng', '0910101010', 'Còn ở');

INSERT INTO HOPDONG VALUES
('HD005', 'CD005', 'PT005', '2024-01-15', '2025-01-15', 'Còn hiệu lực'),
('HD006', 'CD006', 'PT006', '2024-03-10', '2025-03-10', 'Còn hiệu lực');

INSERT INTO PHIEUTINHTIEN VALUES
('PTT05', 'HD005',700000, 3500000, 4200000, '2024-02-15', 'Đã thanh toán', 'Chuyển khoản'),
('PTT06', 'HD006',300000, 4000000, 4300000, '2024-04-10', 'Đã thanh toán', 'Chuyển khoản'),
('PTT07', 'HD006',400000, 3500000, 3900000, '2024-06-15', 'Chưa thanh toán', 'Chuyển khoản'); -- Không hợp lệ do tổng tiền < 4 triệu
INSERT INTO PHONGTRO VALUES
('PT007', 'Phòng 7', 20.0, 'Kiot', 3500000, 'Trống')
INSERT INTO PHONGTRO VALUES
('PT008', 'Phòng 8', 40.0, 'Kiot', 3500000, 'Trống')
select * from PHONGTRO
select * from HOPDONG