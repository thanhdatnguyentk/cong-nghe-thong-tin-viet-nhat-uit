CREATE DATABASE De2122
GO

USE De2122

CREATE TABLE NHANVIEN (
	MANV VARCHAR(3) NOT NULL,
	HOTEN VARCHAR(40),
	NGSINH SMALLDATETIME,
	PHAI VARCHAR(3),
	DIACHI VARCHAR(50),
	MAPHG VARCHAR(2),
	LUONG MONEY
)

CREATE TABLE PHONGBAN(
	MAPHG VARCHAR(2) NOT NULL,
	TENPHG VARCHAR(50),
	TRPHG VARCHAR(3),
	NGNC SMALLDATETIME
)

CREATE TABLE DEAN(
	MADA VARCHAR(5) NOT NULL,
	TENDA VARCHAR(50),
	DDIEM_DA VARCHAR(50),
	MAPHG VARCHAR(2),
	NGBD_DK SMALLDATETIME,
	NGKT_DK SMALLDATETIME
)



CREATE TABLE PHANCONG(
	MANV VARCHAR(3) NOT NULL,
	MADA VARCHAR(5) NOT NULL,
	THOIGIAN INT
)

Go
ALTER TABLE NHANVIEN ADD CONSTRAINT pk_manv primary key(MANV)
alter table PHONGBAN add constraint pk_maphg primary key(MAPHG)
alter table DEAN add constraint pk_mada primary key(MADA)
alter table PHANCONG add constraint fk_pc_manv foreign key(MANV) references NHANVIEN(MANV)
alter table PHANCONG add constraint fk_pc_mada foreign key(MADA) references DEAN(MADA)
alter table NHANVIEN add constraint fk_nv_maphg foreign key(MAPHG) references PHONGBAN(MAPHG)
alter table PHONGBAN add constraint fk_pb_trphg foreign key(TRPHG) references NHANVIEN(MANV)
alter table DEAN add constraint fk_da_maphg foreign key(MAPHG) references PHONGBAN(MAPHG)

alter table PHANCONG drop constraint fk_pc_mada
go
set dateformat dmy
insert into NHANVIEN 
values 
('001','Vuong Ngoc Quyen','22/10/1977','Nu','450 Trung Vuong, HaNoi','QL','30000000'),
('002','Nguyen Thanh Tu','09/01/1975','Nam','731 Tran Hung Dao, Q1, TpHCM','NC','25000000'),
('003','Le Thi Nhan','18/12/1980','Nu','291 Ho Van Hue, QPN, TpHCM','DH','25000000'),
('004','Dinh Ba Tien','09/01/1988','Nam','638 Nguyen Van Cu, Q5, TpHCM','NC','22000000'),
('005','Bui Thuy Vu','19/07/1992','Nam','332 Nguyen Thai Hoc, Q1, TpHCM','DH','23000000')

go
insert into PHONGBAN
values
('QL','Quan Ly','001','22/05/2018'),
('DH','Dieu Hanh','003','10/10/2020'),
('NC','Nghien Cuu','002','15/03/2020')

go
insert into DEAN
values 
('TH001','Tin hoc hoa 1','HANOI','NC','01/02/2018','01/02/2019'),
('TH002','Tin hoc hoa 2','TPHCM','NC','04/06/2018','01/02/2019'),
('DT001','Dao tao 1','NHATRAN','DH','01/02/2017','01/02/2021'),
('DT002','Dao tao 2','HANOI','DH','01/02/2017','01/02/2021')

go 
insert into PHANCONG
values 
('001','TH001','30'),
('001','TH002','12'),
('002','TH001','10'),
('002','TH002','10'),
('002','DT001','10'),
('002','DT002','10'),
('003','TH001','37'),
('004','DT001','22'),
('004','DT002','10')

go
select * from NHANVIEN
select * from PHONGBAN
select * from DEAN
select * from PHANCONG


go
-- cau 2
-- a
alter table NHANVIEN with NOCHECK add constraint ck_nv_luong check (LUONG > 20000000 and MAPHG = 'NC')

--b

--cau 3
--a 
go
select TENPHG, avg(LUONG) from PHONGBAN pb inner join NHANVIEN nv on pb.MAPHG = nv.MAPHG 
group by TENPHG
having AVG(nv.LUONG) > 24000000
order by TENPHG desc
--b
go 
select distinct HOTEN
from DEAN da join PHANCONG pc on da.MADA = pc.MADA join NHANVIEN nv on nv.MANV = pc.MANV
where da.MAPHG = 'NC' and da.DDIEM_DA ='HANOI'

--c 
go
select HOTEN, COUNT(pc.MANV) from PHANCONG pc join NHANVIEN nv on pc.MANV = nv.MANV 
group by nv.HOTEN

--d
go 
select HOTEN
from DEAN da join PHANCONG pc on da.MADA = pc.MADA join NHANVIEN nv on nv.MANV = pc.MANV
where da.MAPHG = 'NC'
except 
select HOTEN
from DEAN da join PHANCONG pc on da.MADA = pc.MADA join NHANVIEN nv on nv.MANV = pc.MANV
where da.MAPHG != 'NC'

--e
go
select * from DEAN --s
where MAPHG = 'DH'

select HOTEN
from NHANVIEN nv
where not exists (
	select * 
	from DEAN da
	where MAPHG = 'DH' 
	and not exists ( 
			select *
			from PHANCONG pc
			where pc.MANV = nv.MANV
			and pc.MADA = da.MADA)
)
			
-- s là các dự án mà phòng điều hành chủ trì
-- r là tên các nhân viên làm việc cho các đề án
-- r /s 
--f
select pb.MAPHG ,max(HOTEN),count(MANV)
from PHONGBAN pb join NHANVIEN nv on pb.MAPHG = nv.MAPHG 

group by pb.MAPHG
having count(MANV) >= all(
                         select top 1 count(nv1.MANV)
                         from PHONGBAN pb1 join NHANVIEN nv1 on pb1.MAPHG = nv1.MAPHG  
                         group by pb1.MAPHG)


