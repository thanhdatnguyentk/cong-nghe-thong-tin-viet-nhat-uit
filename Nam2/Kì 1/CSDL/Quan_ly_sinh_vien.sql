create database Quan_ly_sinh_vien
use Quan_ly_sinh_vien
go

create table SINHVIEN(
	MaSV varchar(10) not null,
	HoTen varchar(50),
	NamSinh smallint,
	MaLop varchar(10)
)

create table KHOA(
	MaKhoa varchar(10) not null,
	TenKhoa varchar(50)
)

create table DANGKY(
	MaSV varchar(10),
	MaMH varchar(10),
	HocKy tinyint,
	NamHoc smallint
)

create table MON(
	MaMH varchar(10) not null,
	TenMH varchar(50),
	SoTC tinyint,
	MaKhoa varchar(10)
)
-- cau 1
alter table SINHVIEN add constraint pk_masv primary key (MaSV)
alter table KHOA add constraint pk_makhoa primary key (MaKhoa)
alter table MON add constraint pk_mamh primary key (MaMH)

alter table DANGKY add constraint fk_dk_masv foreign key (MaSV) references SINHVIEN(MaSV)
alter table DANGKY add constraint fk_dk_mamh foreign key (MaMH) references MON(MaMH)
alter table MON add constraint fk_mon_makhoa foreign key (MaKhoa) references KHOA(MaKhoa)

--cau 2
--a
alter table MON add constraint ck_sotc check (SoTC >= 2 and SoTC <=4)
--b

create trigger trg_namsinh_sinhvien
on SINHVIEN
for update
as 
begin 
	if exists ( select 1 from inserted ist join DANGKY dky on ist.MaSV = dky.MaSV 
					where ist.NamSinh >= dky.NamHoc)
	begin 
		print 'Nam hoc phai lon hon nam sinh';
		rollback;
	end;
end;

create trigger trg_nam_dangky
on DANGKY
for insert, update
as
begin 
	if exists ( select 1 from inserted ist join SINHVIEN sv on ist.MaSV = sv.MaSV 
					where ist.NamHoc < sv.NamSinh)
	begin 
		print 'Nam hoc phai lon hon nam sinh';
		rollback;
	end;
end;

-- Thêm dữ liệu mẫu vào bảng KHOA
INSERT INTO KHOA (MaKhoa, TenKhoa) VALUES
('HTTT', 'Hệ thống thông tin'),
('CNTT', 'Công nghệ thông tin');

-- Thêm dữ liệu mẫu vào bảng MON
INSERT INTO MON (MaMH, TenMH, SoTC, MaKhoa) VALUES
('CS001', 'Hệ quản trị Cơ sở dữ liệu', 3, 'HTTT'),
('CS002', 'Lập trình Java', 3, 'CNTT'),
('CS003', 'Hệ thống thông tin', 4, 'HTTT');

-- Thêm dữ liệu mẫu vào bảng SINHVIEN
INSERT INTO SINHVIEN (MaSV, HoTen, NamSinh, MaLop) VALUES
('SV001', 'Nguyễn Văn A', 2001, 'HTCL2021'),
('SV002', 'Trần Thị B', 2002, 'HTCL2021'),
('SV003', 'Lê Văn C', 2003, 'HTCL2022'),
('SV004', 'Phạm Thị D', 2002, 'HTCL2022');

-- Thêm dữ liệu mẫu vào bảng DANGKY
INSERT INTO DANGKY (MaSV, MaMH, HocKy, NamHoc) VALUES
('SV001', 'CS001', 2, 2023),
('SV001', 'CS002', 2, 2023),
('SV002', 'CS001', 1, 2023),
('SV003', 'CS002', 1, 2023),
('SV003', 'CS003', 1, 2023),
('SV004', 'CS003', 2, 2023);

INSERT INTO DANGKY (MaSV, MaMH, HocKy, NamHoc) VALUES
('SV003', 'CS001', 1, 2023)
-- cau 3
-- a
select HoTen from SINHVIEN where MaLop = 'HTCL2022' order by HoTen ASC
-- b
select SINHVIEN.MaSV, SINHVIEN.HoTen, count(MaMH) as SoLuongMonDK from SINHVIEN join DANGKY on SINHVIEN.MaSV = DANGKY.MaSV
where HocKy = 1 and NamHoc = 2023
group by SINHVIEN.MaSV, SINHVIEN.HoTen
--c
select MaSV, HoTen from SINHVIEN where MaLop = 'HTCL2022'
except
select sv.MaSV, sv.HoTen from SINHVIEN sv join DANGKY dk on sv.MaSV = dk.MaSV
join MON mon on dk.MaMH = mon.MaMH 
where MaLop = 'HTCL2022' and TenMH ='Hệ quản trị Cơ sở dữ liệu'
--d
select sv.HoTen from SINHVIEN sv join DANGKY dk on sv.MaSV = dk.MaSV
join MON mon on dk.MaMH = mon.MaMH 
where MaLop = 'HTCL2021' and TenMH ='Hệ quản trị Cơ sở dữ liệu' and HocKy = 2 and NamHoc = 2023
intersect
select sv.HoTen from SINHVIEN sv join DANGKY dk on sv.MaSV = dk.MaSV
join MON mon on dk.MaMH = mon.MaMH 
where MaLop = 'HTCL2021' and TenMH ='Lập trình Java'and HocKy = 2 and NamHoc = 2023
--e
select HoTen from SINHVIEN
where not exists (	
	select * from MON join KHOA on MON.MaKhoa = KHOA.MaKhoa
	where TenKhoa = 'Hệ thống thông tin' and 
	not exists ( 
		select * from DANGKY
		where SINHVIEN. MaSV = DANGKY.MaSV and
			MON.MaMH = DANGKY.MaMH
		)
	)

--f
select top 1 MON.MaMH, TenMH, count(MON.MaMH) as SoLuongDK from MON join DANGKY on MON.MaMH = DANGKY.MaMH
where HocKy =1 and NamHoc = 2023
group by MON.MaMH, TenMH
order by (SoLuongDK) DESC