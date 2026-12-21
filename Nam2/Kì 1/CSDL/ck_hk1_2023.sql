create database CK_HKI_2023_2024
use CK_HKI_2023_2024

go
create table KHACHHANG(
	MAKH varchar(5) not null,
	TENKH varchar(40),
	DIACHI varchar(40),
	LOAIKH varchar(20)
)

create table LOAICAY(
	MALC varchar(5) not null,
	TENLC varchar(40),
	XUATXU varchar(20),
	GIA money
)

create table HOADON(
	SOHD varchar(5) not null,
	NGHD smalldatetime,
	MAKH varchar(5),
	KHUYENMAI int
)


Create table CTHD(
	SOHD varchar(5),
	MALC varchar(5),
	SOLUONG int
)

go
select* from HOADON
insert into KHACHHANG values
('KH01', 'Liz Kim Cuong', 'Ha Noi', 'Vang lai'),
('KH02', 'Ivone Dieu Linh', 'Da Nang', 'Thuong xuyen'),
('KH03', 'Emma Nhat Khanh', 'TPHCM', 'Vang lai')


insert into LOAICAY values
('LC01', 'Xuong rong tai tho','Mexico', 180000),
('LC02', 'Sen thach ngoc','Anh', 300000),
('LC03', 'Ba mau rau','Nam Phi', 270000)

set dateformat dmy
insert into HOADON values 
('00001', '22/11/2017','KH01', 5),
('00002', '4/12/2017','KH03', 5),
('00003', '10/12/2017','KH02', 10)

insert into CTHD values
('00001', 'LC01', 1),
('00001', 'LC02', 2),
('00003', 'LC03', 5)

-- add constraint
go
alter table KHACHHANG add constraint pk_makh primary key(MAKH)
alter table LOAICAY add constraint pk_malc primary key(MALC)
alter table HOADON add constraint pk_sohd primary key(SOHD)
alter table HOADON add constraint fk_hoadon_makh foreign key(MAKH) references KHACHHANG(MAKH)
alter table CTHD add constraint fk_cthd_sohd foreign key(SOHD) references HOADON(SOHD)
alter table CTHD add constraint fk_cthd_malc foreign key(MALC) references LOAICAY(MALC)

--3
alter table LOAICAY add constraint ck_xuatxu check ( XUATXU != 'Anh' or GIA > 250000)

--4

--5
select SOHD from HOADON
where MONTH(NGHD) in (10, 11, 12) and YEAR(NGHD) = 2017
order by KHUYENMAI ASC

--6 
select top 1 LOAICAY.MALC 
from LOAICAY join CTHD on LOAICAY.MALC = CTHD.MALC join HOADON on HOADON.SOHD = CTHD.SOHD
where MONTH(HOADON.NGHD) = 12 and YEAR(HOADON.NGHD) = 2017
order by CTHD.SOLUONG DESC

--7
select LOAICAY.MALC
from LOAICAY join CTHD on CTHD.MALC = LOAICAY.MALC
join HOADON on HOADON.SOHD = CTHD.SOHD
join KHACHHANG on HOADON.MAKH = KHACHHANG.MAKH
where KHACHHANG.LOAIKH = 'Thuong xuyen'
intersect
select LOAICAY.MALC
from LOAICAY join CTHD on CTHD.MALC = LOAICAY.MALC
join HOADON on HOADON.SOHD = CTHD.SOHD
join KHACHHANG on HOADON.MAKH = KHACHHANG.MAKH
where KHACHHANG.LOAIKH = 'Vang lai'

--8
select MAKH from KHACHHANG
where not exists (
	select * from LOAICAY
	where not exists (
		select * from HOADON hd join CTHD cthd on hd.SOHD = cthd.SOHD
		where ( hd.MAKH = KHACHHANG.MAKH and cthd.MALC = LOAICAY.MALC)
		)
	)


